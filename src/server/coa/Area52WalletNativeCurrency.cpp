#include "Area52WalletRuntime.h"
#include "Area52WalletNativeCurrency.h"
#include "Area52WalletSnapshot.h"
#include "Config.h"
#include "DatabaseEnv.h"
#include "ObjectAccessor.h"
#include "Player.h"
#include "Realm.h"
#include "WorldSession.h"
#include "WorldSessionMgr.h"
#include <algorithm>
#include <limits>
#include <set>

namespace Area52::Wallet
{
namespace
{
bool Recover(Player& player)
{
    player.RequireWalletRecovery();
    player.GetSession()->KickPlayer("Wallet native currency requires reload");
    return false;
}
}

bool RefreshNativeCurrencies(Player& player)
{
    for (auto const& [currency, field] : {
        std::pair<std::uint32_t, std::uint16_t>{ITEM_HONOR_POINTS_ID, PLAYER_FIELD_HONOR_CURRENCY},
        {ITEM_ARENA_POINTS_ID, PLAYER_FIELD_ARENA_CURRENCY}})
    {
        if (!UsesSharedCurrency(player, currency))
            continue;
        auto amount = ReadAvailableCurrency(player, currency);
        if (!amount)
            return false;
        player.SetUInt32Value(field, std::uint32_t(std::min<Amount>(*amount,
            std::numeric_limits<std::uint32_t>::max())));
        if (*amount)
            player.AddKnownCurrency(currency);
    }
    return true;
}

QueueResult ModifyNativeCurrency(Player& player, std::uint32_t currency, std::int32_t amount,
    CharacterDatabaseTransaction const& transaction)
{
    if (!UsesSharedCurrency(player, currency))
        return QueueResult::Legacy;
    if (amount && QueueCurrency(player, currency, amount < 0 ? Amount(-std::int64_t(amount)) : 0,
        amount > 0 ? Amount(amount) : 0) != QueueResult::Queued)
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    if (!RefreshNativeCurrencies(player) || (transaction && !AppendPending(player, transaction)))
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    return QueueResult::Queued;
}

QueueResult SetNativeCurrency(Player& player, std::uint32_t currency, Amount amount)
{
    if (!UsesSharedCurrency(player, currency))
        return QueueResult::Legacy;
    auto before = ReadAvailableCurrency(player, currency);
    if (!before)
        return QueueResult::Rejected;
    if (*before != amount && QueueCurrency(player, currency, *before > amount ? *before - amount : 0,
        amount > *before ? amount - *before : 0) != QueueResult::Queued)
        return QueueResult::Rejected;
    return RefreshNativeCurrencies(player) ? QueueResult::Queued : QueueResult::Rejected;
}

QueueResult ResetAllNativeCurrency(std::uint32_t currency)
{
    if (currency != ITEM_HONOR_POINTS_ID && currency != ITEM_ARENA_POINTS_ID)
        return QueueResult::Rejected;
    if (!RuntimeReady())
        return QueueResult::Rejected;
    if (!RuntimeEnabled())
        return QueueResult::Legacy;
    std::vector<Player*> players;
    sWorldSessionMgr->DoForAllOnlinePlayers([&](Player* player) { players.push_back(player); });
    for (auto* player : players)
        if (!FlushPending(*player))
            return QueueResult::Rejected;
    auto rows = CharacterDatabase.Query("SELECT CAST(0 AS UNSIGNED),CAST(0 AS UNSIGNED) UNION ALL "
        "SELECT CAST(account_id AS UNSIGNED),balance FROM area52_account_wallet_balance "
        "WHERE realm_id={} AND currency_id={} AND balance>0", realm.Id.Realm, currency);
    if (!rows)
        return QueueResult::Rejected;
    std::vector<Checkout> checkouts;
    do
    {
        auto* fields = rows->Fetch();
        uint32 account = uint32(fields[0].Get<uint64>());
        if (!account)
            continue;
        Checkout checkout;
        if (PrepareSettlement(realm.Id.Realm, account, {{currency, fields[1].Get<uint64>(), 0}}, checkout)
            != CheckoutResult::Ready)
            return QueueResult::Rejected;
        checkouts.push_back(std::move(checkout));
    } while (rows->NextRow());
    if (checkouts.empty())
        return QueueResult::Legacy;
    auto transaction = CharacterDatabase.BeginTransaction();
    transaction->Append(currency == ITEM_HONOR_POINTS_ID ? "UPDATE characters SET totalHonorPoints=0" :
        "UPDATE characters SET arenaPoints=0");
    if (!AppendSettlements(transaction, checkouts))
        return QueueResult::Rejected;
    if (CommitSettlements(transaction, checkouts) != SettlementResult::Committed)
    {
        for (auto* player : players)
            Recover(*player);
        return QueueResult::Rejected;
    }
    for (auto* player : players)
    {
        if (UsesSharedCurrency(*player, currency))
        {
            if (!RefreshNativeCurrencies(*player))
                Recover(*player);
            NotifyWalletChanged(*player->GetSession());
        }
        else if (currency == ITEM_HONOR_POINTS_ID)
            player->SetHonorPoints(0);
        else
            player->SetArenaPoints(0);
    }
    return QueueResult::Queued;
}

QueueResult AwardWeeklyArenaPoints(std::map<ObjectGuid, std::uint32_t> const& awards,
    std::function<bool(CharacterDatabaseTransaction const&)> const& appendSource)
{
    if (!RuntimeReady())
        return QueueResult::Rejected;
    if (!RuntimeEnabled())
        return QueueResult::Legacy;
    std::map<std::uint32_t, Amount> byAccount;
    std::map<ObjectGuid, std::uint32_t> owners;
    for (auto const& [guid, points] : awards)
    {
        auto row = CharacterDatabase.Query("SELECT account FROM characters WHERE guid={}", guid.GetCounter());
        if (!row)
            return QueueResult::Rejected;
        auto const account = row->Fetch()[0].Get<std::uint32_t>();
        owners.emplace(guid, account);
        if (points > MaximumBalance - byAccount[account])
            return QueueResult::Rejected;
        byAccount[account] += points;
        if (Player* player = ObjectAccessor::FindPlayer(guid))
            if (!FlushPending(*player))
                return QueueResult::Rejected;
    }
    std::vector<Checkout> checkouts;
    std::set<std::uint32_t> shared;
    for (auto const& [account, points] : byAccount)
    {
        if (!points)
            continue;
        Checkout checkout;
        auto result = PrepareSettlement(realm.Id.Realm, account, {{ITEM_ARENA_POINTS_ID, 0, points}}, checkout);
        if (result == CheckoutResult::Legacy)
            continue;
        if (result != CheckoutResult::Ready)
            return QueueResult::Rejected;
        shared.insert(account);
        checkouts.push_back(std::move(checkout));
    }
    if (shared.empty())
        return QueueResult::Legacy;
    auto transaction = CharacterDatabase.BeginTransaction();
    if (!appendSource || !appendSource(transaction))
        return QueueResult::Rejected;
    for (auto const& [guid, points] : awards)
        if (!shared.contains(owners.at(guid)))
        {
            auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_UPD_CHAR_ARENA_POINTS);
            statement->SetData(0, points);
            statement->SetData(1, guid.GetCounter());
            transaction->Append(statement);
        }
    if (!AppendSettlements(transaction, checkouts))
        return QueueResult::Rejected;
    if (CommitSettlements(transaction, checkouts) != SettlementResult::Committed)
    {
        for (auto const& [guid, points] : awards)
            if (Player* player = ObjectAccessor::FindPlayer(guid))
                Recover(*player);
        return QueueResult::Rejected;
    }
    for (auto const& [guid, points] : awards)
        if (Player* player = ObjectAccessor::FindPlayer(guid))
        {
            if (shared.contains(owners.at(guid)))
            {
                if (!RefreshNativeCurrencies(*player))
                    Recover(*player);
                NotifyWalletChanged(*player->GetSession());
            }
            else
                player->ModifyArenaPoints(points);
        }
    return QueueResult::Queued;
}
}
