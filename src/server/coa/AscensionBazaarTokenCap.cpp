/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#include "Area52WalletPending.h"
#include "AscensionBazaarTokenCap.h"
#include "CharacterCache.h"
#include "Chat.h"
#include "ChatCommand.h"
#include "CommandScript.h"
#include "Config.h"
#include "DatabaseEnv.h"
#include "GameTime.h"
#include "Item.h"
#include "Mail.h"
#include "Player.h"
#include "StringFormat.h"
#include "WorldSession.h"
#include <algorithm>
#include <limits>
#include <mutex>
#include <unordered_map>

using namespace Acore::ChatCommands;

namespace
{
constexpr uint32 CAPPED_REMINDER_INTERVAL_SECONDS = 300;
constexpr uint32 TIRAXIS = 900007;

struct Window
{
    uint32 start = 0;
    uint32 earned = 0;
    uint32 lastNotice = 0;
};

std::mutex capLock;
std::unordered_map<uint32, Window> windows;
std::unordered_map<uint32, uint64> reservations;
uint64 nextReservation = 0;

uint32 Now()
{
    return uint32(GameTime::GetGameTime().count());
}

uint32 WindowSeconds()
{
    return std::max<uint32>(1, sConfigMgr->GetOption<uint32>("CoA.BazaarTokens.HourlyCap.WindowSeconds", 3600));
}

CharacterDatabasePreparedStatement* SelectWindow(uint32 accountId)
{
    auto* stmt = CharacterDatabase.GetPreparedStatement(CHAR_SEL_BAZAAR_TOKEN_HOURLY_CAP);
    stmt->SetData(0, accountId);
    return stmt;
}

Window ReadWindow(PreparedQueryResult const& result)
{
    if (!result)
        return {};

    return {uint32((*result)[0].Get<uint64>()), uint32((*result)[1].Get<uint64>()), 0};
}

Window& WindowRef(uint32 accountId, std::unique_lock<std::mutex>& lock)
{
    auto itr = windows.find(accountId);
    if (itr != windows.end())
        return itr->second;

    lock.unlock();
    Window const window = ReadWindow(CharacterDatabase.Query(SelectWindow(accountId)));
    lock.lock();
    return windows.try_emplace(accountId, window).first->second;
}

void Write(CharacterDatabaseStatements statement, uint32 accountId, Window const& window)
{
    CharacterDatabasePreparedStatement* stmt = CharacterDatabase.GetPreparedStatement(statement);
    stmt->SetData(0, accountId);
    stmt->SetData(1, window.start);
    stmt->SetData(2, window.earned);
    CharacterDatabase.Execute(stmt);
}

void SaveIfNewer(uint32 accountId, Window const& window)
{
    Write(CHAR_INS_BAZAAR_TOKEN_HOURLY_CAP_IF_NEWER, accountId, window);
}

void Overwrite(uint32 accountId, Window const& window)
{
    Write(CHAR_REP_BAZAAR_TOKEN_HOURLY_CAP, accountId, window);
}

bool Expired(Window const& window, uint32 now)
{
    return !window.start || now >= window.start + WindowSeconds();
}

uint32 MinutesLeft(Window const& window, uint32 now)
{
    uint32 const end = window.start + WindowSeconds();
    return end > now ? (end - now + 59) / 60 : 0;
}
}

AscensionBazaarTokenCap::Reservation::~Reservation()
{
    if (!lease)
        return;
    std::lock_guard guard(capLock);
    auto found = reservations.find(account);
    if (found != reservations.end() && found->second == lease)
        reservations.erase(found);
}

bool AscensionBazaarTokenCap::Reserve(Player* player, uint32 count, Reservation& reservation)
{
    if (!player || !player->GetSession() || reservation.lease)
        return false;
    reservation.allowed = count;
    uint32 const cap = GetCap();
    if (!count || !cap)
        return true;
    std::unique_lock guard(capLock);
    uint32 const account = player->GetSession()->GetAccountId();
    if (reservations.contains(account))
        return false;
    Window const previous = WindowRef(account, guard);
    if (reservations.contains(account))
        return false;
    uint32 const now = Now();
    Window next = Expired(previous, now) ? Window{now, 0, 0} : previous;
    reservation.allowed = next.earned < cap ? std::min(count, cap - next.earned) : 0;
    next.earned += reservation.allowed;
    reservation.account = account;
    reservation.beforeStart = previous.start;
    reservation.beforeEarned = previous.earned;
    reservation.afterStart = next.start;
    reservation.afterEarned = next.earned;
    if (++nextReservation == 0)
        ++nextReservation;
    reservation.lease = nextReservation;
    reservations.emplace(account, reservation.lease);
    return true;
}

bool AscensionBazaarTokenCap::AppendReservation(CharacterDatabaseTransaction transaction,
    Reservation const& reservation)
{
    if (!transaction)
        return false;
    if (!reservation.lease || !reservation.allowed)
        return true;
    std::lock_guard guard(capLock);
    auto found = reservations.find(reservation.account);
    if (found == reservations.end() || found->second != reservation.lease)
        return false;
    transaction->Append("INSERT IGNORE INTO account_bazaar_token_hourly_cap(account,window_start,earned) VALUES({},0,0)",
        reservation.account);
    transaction->Append("UPDATE account_bazaar_token_hourly_cap SET window_start={},earned={} "
        "WHERE account={} AND window_start={} AND earned={}", reservation.afterStart, reservation.afterEarned,
        reservation.account, reservation.beforeStart, reservation.beforeEarned);
    transaction->Append("INSERT INTO area52_account_wallet_cap_guard(account,matched_rows) VALUES({},ROW_COUNT())",
        reservation.account);
    transaction->Append("DELETE FROM area52_account_wallet_cap_guard WHERE account={}", reservation.account);
    return true;
}

bool AscensionBazaarTokenCap::ConfirmReservation(Player* player, Reservation& reservation)
{
    if (!reservation.lease)
        return true;
    bool notify = false;
    uint32 minutesLeft = 0;
    {
        std::lock_guard guard(capLock);
        auto found = reservations.find(reservation.account);
        if (found == reservations.end() || found->second != reservation.lease)
            return false;
        if (reservation.allowed)
            windows[reservation.account] = Window{reservation.afterStart, reservation.afterEarned, 0};
        auto& window = windows[reservation.account];
        uint32 const now = Now();
        if (window.earned >= GetCap() &&
            (reservation.allowed || now >= window.lastNotice + CAPPED_REMINDER_INTERVAL_SECONDS))
        {
            window.lastNotice = now;
            minutesLeft = MinutesLeft(window, now);
            notify = true;
        }
        reservations.erase(found);
        reservation.lease = 0;
    }
    if (notify)
        ChatHandler(player->GetSession()).PSendSysMessage(
            "You have reached the limit of {} Bazaar Tokens per hour. You can earn Bazaar Tokens again in {} min.",
            GetCap(), std::max<uint32>(1, minutesLeft));
    SendClientState(player);
    return true;
}

uint32 AscensionBazaarTokenCap::GetCap()
{
    return sConfigMgr->GetOption<uint32>("CoA.BazaarTokens.HourlyCap.Amount", 0);
}

void AscensionBazaarTokenCap::WarmAccount(Player* player)
{
    WorldSession* session = player->GetSession();
    uint32 const accountId = session->GetAccountId();
    {
        std::lock_guard<std::mutex> lock(capLock);
        if (windows.contains(accountId))
            return;
    }

    session->GetQueryProcessor().AddCallback(CharacterDatabase.AsyncQuery(SelectWindow(accountId))
        .WithPreparedCallback([accountId](PreparedQueryResult result)
        {
            if (!result)
                return;

            std::lock_guard<std::mutex> lock(capLock);
            windows.try_emplace(accountId, ReadWindow(result));
        }));
}

uint32 AscensionBazaarTokenCap::Claim(Player* player, uint32 count)
{
    if (!player || !player->GetSession())
        return count;

    return ClaimForAccount(player->GetSession()->GetAccountId(), player, count);
}

uint32 AscensionBazaarTokenCap::ClaimForAccount(uint32 accountId, Player* player, uint32 count)
{
    uint32 const cap = GetCap();
    if (!accountId || !count || !cap)
        return count;

    if (player && !player->GetSession())
        player = nullptr;

    uint32 const now = Now();
    uint32 allowed = 0;
    uint32 minutesLeft = 0;
    bool notify = false;
    {
        std::unique_lock<std::mutex> guard(capLock);
        if (reservations.contains(accountId))
            return 0;
        Window& window = WindowRef(accountId, guard);
        if (reservations.contains(accountId))
            return 0;
        if (Expired(window, now))
            window = Window{ now, 0, 0 };

        allowed = window.earned < cap ? std::min(count, cap - window.earned) : 0;
        if (allowed)
        {
            window.earned += allowed;
            SaveIfNewer(accountId, window);
        }

        if (player && window.earned >= cap &&
            (allowed || now >= window.lastNotice + CAPPED_REMINDER_INTERVAL_SECONDS))
        {
            window.lastNotice = now;
            minutesLeft = MinutesLeft(window, now);
            notify = true;
        }
    }

    if (notify)
        ChatHandler(player->GetSession()).PSendSysMessage(
            "You have reached the limit of {} Bazaar Tokens per hour. You can earn Bazaar Tokens again in {} min.",
            cap, std::max<uint32>(1, minutesLeft));

    if (player && (allowed || notify))
        SendClientState(player);

    return allowed;
}

void AscensionBazaarTokenCap::Refund(uint32 accountId, uint32 count)
{
    if (!accountId || !count || !GetCap())
        return;

    std::unique_lock<std::mutex> guard(capLock);
    Window& window = WindowRef(accountId, guard);
    if (Expired(window, Now()))
        return;

    window.earned -= std::min(count, window.earned);
    Overwrite(accountId, window);
}

AscensionBazaarTokenCap::Allowance AscensionBazaarTokenCap::GetAllowance(uint32 accountId)
{
    uint32 const cap = GetCap();
    if (!cap)
        return {};

    std::unique_lock<std::mutex> guard(capLock);
    Window const& window = WindowRef(accountId, guard);
    if (Expired(window, Now()))
        return { cap, 0, 0, 0 };

    return { cap, std::min(window.earned, cap), window.start, window.start + WindowSeconds() };
}

uint32 AscensionBazaarTokenCap::LimitReward(Player* player, uint32 itemId, uint32 count)
{
    return itemId == TOKEN_ITEM ? Claim(player, count) : count;
}

uint32 AscensionBazaarTokenCap::Give(Player* player, uint32 count)
{
    if (!player || !player->GetSession() || player->GetSession()->IsBot())
        return 0;
    if (Area52::Wallet::UsesSharedCurrency(*player, TOKEN_ITEM))
    {
        if (player->IsBeingTeleportedFar() || !Area52::Wallet::FlushPending(*player))
            return 0;
        Reservation reservation;
        if (!Reserve(player, count, reservation))
            return 0;
        if (!reservation.allowed)
        {
            ConfirmReservation(player, reservation);
            return 0;
        }
        if (Area52::Wallet::QueueCurrency(*player, TOKEN_ITEM, 0, reservation.allowed)
            != Area52::Wallet::QueueResult::Queued)
            return 0;
        auto transaction = CharacterDatabase.BeginTransaction();
        if (!AppendReservation(transaction, reservation))
        {
            player->RequireWalletRecovery();
            player->GetSession()->KickPlayer("Wallet token cap requires reload");
            return 0;
        }
        player->SaveToDB(transaction, false, false);
        if (!Area52::Wallet::AppendPending(*player, transaction))
            return 0;
        CharacterDatabase.AsyncCommitTransaction(transaction).m_future.get();
        if (!Area52::Wallet::ResolvePending(*player, true))
            return 0;
        if (!ConfirmReservation(player, reservation))
        {
            player->RequireWalletRecovery();
            player->GetSession()->KickPlayer("Wallet token cap confirmation requires reload");
            return 0;
        }
        return reservation.allowed;
    }
    count = Claim(player, count);
    if (!count)
        return 0;
    ItemPosCountVec dest;
    if (player->CanStoreNewItem(NULL_BAG, NULL_SLOT, dest, TOKEN_ITEM, count) == EQUIP_ERR_OK)
    {
        if (Item* item = player->StoreNewItem(dest, TOKEN_ITEM, true))
            player->SendNewItem(item, count, true, false);
    }
    else if (Item* item = Item::CreateItem(TOKEN_ITEM, count, player))
    {
        CharacterDatabaseTransaction trans = CharacterDatabase.BeginTransaction();
        item->SaveToDB(trans);
        MailDraft("Bazaar Tokens", "Your bags were full, so your Bazaar Tokens were sent by mail.")
            .AddItem(item)
            .SendMailTo(trans, MailReceiver(player), MailSender(MAIL_CREATURE, TIRAXIS));
        CharacterDatabase.CommitTransaction(trans);
    }
    return count;
}

std::string AscensionBazaarTokenCap::Describe(uint32 accountId)
{
    uint32 const cap = GetCap();
    if (!cap)
        return "Bazaar Tokens have no hourly limit.";

    uint32 const now = Now();
    std::unique_lock<std::mutex> guard(capLock);
    Window const& window = WindowRef(accountId, guard);
    if (Expired(window, now))
        return Acore::StringFormat("Bazaar Tokens this hour: 0 of {}. The hour starts with the next token earned.", cap);

    return Acore::StringFormat("Bazaar Tokens this hour: {} of {}. The hour ends in {} min.",
        std::min(window.earned, cap), cap, std::max<uint32>(1, MinutesLeft(window, now)));
}

void AscensionBazaarTokenCap::Set(uint32 accountId, uint32 earned, uint32 secondsAgo)
{
    uint32 const now = Now();
    std::unique_lock<std::mutex> guard(capLock);
    if (reservations.contains(accountId))
        return;
    Window& window = WindowRef(accountId, guard);
    window = Window{ now - std::min(secondsAgo, now), earned, 0 };
    Overwrite(accountId, window);
}

bool AscensionBazaarTokenCap::GetOpenWindow(uint32 accountId, uint32& remaining, uint32& secondsLeft)
{
    uint32 const cap = GetCap();
    if (!cap)
        return false;

    uint32 const now = Now();
    std::unique_lock<std::mutex> guard(capLock);
    Window const& window = WindowRef(accountId, guard);
    if (Expired(window, now))
        return false;

    remaining = cap - std::min(window.earned, cap);
    secondsLeft = window.start + WindowSeconds() - now;
    return true;
}

class AscensionBazaarTokenCapCommands final : public CommandScript
{
public:
    AscensionBazaarTokenCapCommands() : CommandScript("AscensionBazaarTokenCapCommands") { }

    ChatCommandTable GetCommands() const override
    {
        static ChatCommandTable capTable =
        {
            { "", HandleStatus, SEC_PLAYER, Console::No },
            { "set", HandleSet, SEC_GAMEMASTER, Console::Yes },
            { "reset", HandleReset, SEC_GAMEMASTER, Console::Yes },
        };
        static ChatCommandTable commandTable =
        {
            { "tokencap", capTable },
        };
        return commandTable;
    }

    static bool HandleStatus(ChatHandler* handler)
    {
        handler->SendSysMessage(AscensionBazaarTokenCap::Describe(handler->GetSession()->GetAccountId()));
        return true;
    }

    static bool HandleSet(ChatHandler* handler, Optional<PlayerIdentifier> target, uint32 earned,
        Optional<uint32> minutesAgo)
    {
        return Change(handler, target, earned, minutesAgo.value_or(0) * 60);
    }

    static bool HandleReset(ChatHandler* handler, Optional<PlayerIdentifier> target)
    {
        return Change(handler, target, 0, std::numeric_limits<uint32>::max());
    }

private:
    static bool Change(ChatHandler* handler, Optional<PlayerIdentifier> target, uint32 earned, uint32 secondsAgo)
    {
        if (!target)
            target = PlayerIdentifier::FromTargetOrSelf(handler);
        if (!target)
        {
            handler->SendErrorMessage(LANG_PLAYER_NOT_FOUND);
            return false;
        }

        uint32 const accountId = target->IsConnected()
            ? target->GetConnectedPlayer()->GetSession()->GetAccountId()
            : sCharacterCache->GetCharacterAccountIdByGuid(target->GetGUID());
        if (!accountId)
        {
            handler->SendErrorMessage(LANG_PLAYER_NOT_FOUND);
            return false;
        }

        AscensionBazaarTokenCap::Set(accountId, earned, secondsAgo);
        if (target->IsConnected())
            AscensionBazaarTokenCap::SendClientState(target->GetConnectedPlayer());
        handler->PSendSysMessage("{} (account {}): {}", target->GetName(), accountId,
            AscensionBazaarTokenCap::Describe(accountId));
        return true;
    }
};

void AddSC_AscensionBazaarTokenCap()
{
    new AscensionBazaarTokenCapCommands();
}
