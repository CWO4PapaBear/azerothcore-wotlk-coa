#include "Area52WalletRuntime.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletNativeCurrency.h"
#include "Area52WalletPending.h"
#include "Area52WalletSnapshot.h"
#include "Area52WalletCurrencyCatalog.h"
#include "AscensionFreePick.h"
#include "Config.h"
#include "DatabaseEnv.h"
#include "QueryResult.h"
#include "Player.h"
#include "Realm.h"
#include "Transaction.h"
#include "World.h"
#include "WorldSession.h"
#include "WorldSessionMgr.h"
#include <algorithm>
#include <chrono>
#include <limits>

namespace Area52::Wallet
{
namespace
{
thread_local bool preparingPending = false;

struct PreparationGuard
{
    bool Previous = preparingPending;
    PreparationGuard() { preparingPending = true; }
    ~PreparationGuard() { preparingPending = Previous; }
};

bool Recover(Player& player)
{
    player.RequireWalletRecovery();
    player.GetSession()->KickPlayer("Wallet save requires authoritative reload");
    return false;
}

std::vector<Mutation> Requests(std::map<std::uint32_t, Mutation> const& changes)
{
    std::vector<Mutation> result;
    for (auto const& [currency, change] : changes)
        if (change.Debit || change.Credit)
            result.push_back(change);
    if (result.empty())
        result.push_back({0, 0, 0});
    return result;
}

bool Merge(Mutation& previous, Amount debit, Amount credit)
{
    Amount const cancelCredit = std::min(previous.Credit, debit);
    previous.Credit -= cancelCredit;
    debit -= cancelCredit;
    Amount const cancelDebit = std::min(previous.Debit, credit);
    previous.Debit -= cancelDebit;
    credit -= cancelDebit;
    if (debit > MaximumBalance - previous.Debit || credit > MaximumBalance - previous.Credit)
        return false;
    previous.Debit += debit;
    previous.Credit += credit;
    return true;
}

void Project(Player& player, Checkout const& checkout)
{
    for (auto const& row : checkout.Plan.Rows)
        if (!row.Change.Currency)
            player.SetUInt32Value(PLAYER_FIELD_COINAGE,
                std::uint32_t(std::min<Amount>(row.After.Value, MAX_MONEY_AMOUNT)));
}

std::optional<Amount> ReadGold(Player const& player)
{
    auto state = player.GetAccountWalletState();
    Mutation change{0, 0, 0};
    if (auto found = state->Changes.find(0); found != state->Changes.end())
        change = found->second;
    Checkout checkout;
    PreparationGuard guard;
    if (PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), {change}, checkout)
        != CheckoutResult::Ready || checkout.Plan.Rows.size() != 1)
        return {};
    return checkout.Plan.Rows.front().After.Value;
}
}

bool InitializePending(Player& player)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return true;
    if (!RuntimeReady())
        return false;
    if (!RuntimeEnabled())
        return true;
    Checkout checkout;
    auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), {{0, 0, 0}}, checkout);
    if (result == CheckoutResult::Legacy)
        return true;
    if (result != CheckoutResult::Ready)
        return false;
    player.GetAccountWalletState() = std::make_shared<PendingState>();
    Project(player, checkout);
    return RefreshNativeCurrencies(player) && RefreshGoldProjection(player);
}

bool ResolvePending(Player& player, bool wait)
{
    auto state = player.GetAccountWalletState();
    if (!state)
        return true;
    if (player.RequiresWalletRecovery())
        return false;
    if (!state->Completion.valid())
        return true;
    auto const timeout = wait ? std::chrono::seconds(5) : std::chrono::seconds(0);
    if (state->Completion.wait_for(timeout) != std::future_status::ready)
        return false;
    bool const acknowledged = state->Completion.get();
    if (ResolveSettlement(state->InFlight, acknowledged) != SettlementResult::Committed)
        return Recover(player);
    state->Completion = {};
    state->TransactionRef.reset();
    state->InFlight = {};
    NotifyWalletChanged(*player.GetSession());
    return true;
}

QueueResult QueueCurrency(Player& player, std::uint32_t currency, Amount debit, Amount credit)
{
    if (!UsesSharedCurrency(player, currency))
        return QueueResult::Legacy;
    return QueueCurrencies(player, {{currency, debit, credit}});
}

bool UsesSharedCurrency(Player const& player, std::uint32_t currency)
{
    return player.GetAccountWalletState() && !IsCharacterSpecific(currency) &&
        (currency == 0 || currency == 43308 || currency == 43307 || IsSharedItemCurrency(currency));
}

QueueResult QueueCurrencies(Player& player, std::vector<Mutation> const& input)
{
    auto state = player.GetAccountWalletState();
    if (!state)
        return QueueResult::Legacy;
    if (input.empty())
        return QueueResult::Rejected;
    if (!ResolvePending(player, true))
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    auto changes = state->Changes;
    auto steps = state->ReserveSteps;
    bool const receiptOnly = input.size() == 1 && input.front() == Mutation{0, 0, 0};
    for (auto const& change : input)
    {
        if (!UsesSharedCurrency(player, change.Currency) || (!receiptOnly && !change.Debit && !change.Credit))
            return QueueResult::Rejected;
        if (change.Currency == BazaarToken)
            steps.push_back({ReserveIntent::Spend, change.Debit, change.Credit, 0, 0, 0});
        auto [position, inserted] = changes.try_emplace(change.Currency, Mutation{change.Currency, 0, 0});
        if (!Merge(position->second, change.Debit, change.Credit))
            return QueueResult::Rejected;
    }
    Checkout checkout;
    PreparationGuard guard;
    auto const result = steps.empty() ?
        PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), Requests(changes), checkout) :
        PrepareOrderedSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), Requests(changes), checkout, steps);
    if (result != CheckoutResult::Ready)
        return QueueResult::Rejected;
    state->Changes = std::move(changes);
    state->ReserveSteps = std::move(steps);
    state->Pending = std::move(checkout);
    Project(player, state->Pending);
    return QueueResult::Queued;
}

QueueResult QueuePhysicalReserve(Player& player, Amount debit, Amount credit, Amount boundCredit, ReserveIntent intent)
{
    auto state = player.GetAccountWalletState();
    if (!state)
        return QueueResult::Legacy;
    if (!ResolvePending(player, true) || (!debit && !credit) || boundCredit > credit)
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    auto steps = state->ReserveSteps;
    steps.push_back({intent, 0, 0, boundCredit, debit, credit});
    PreparationGuard guard;
    Checkout checkout;
    if (PrepareOrderedSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), Requests(state->Changes), checkout,
        steps) != CheckoutResult::Ready)
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    state->Changes.try_emplace(0, Mutation{0, 0, 0});
    auto const& plan = checkout.Reserve;
    state->Reserve = {ReserveIntent::Spend, plan.BoundCredit, plan.PhysicalDebit, plan.PhysicalCredit};
    state->ReserveSteps = std::move(steps);
    state->Pending = std::move(checkout);
    return QueueResult::Queued;
}

std::optional<Amount> ReadAvailableCurrency(Player& player, std::uint32_t currency)
{
    if (!UsesSharedCurrency(player, currency) || !ResolvePending(player, true))
        return {};
    auto state = player.GetAccountWalletState();
    if (!currency)
        return ReadGold(player);
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_BALANCES_SYNC);
    statement->SetData(0, realm.Id.Realm);
    statement->SetData(1, player.GetSession()->GetAccountId());
    auto result = CharacterDatabase.Query(statement);
    if (!result)
        return {};
    Amount available = 0;
    do
    {
        auto* fields = result->Fetch();
        if (!fields[0].Get<std::uint64_t>() && fields[1].Get<std::uint64_t>() == currency)
            available = fields[2].Get<std::uint64_t>();
    } while (result->NextRow());
    if (auto found = state->Changes.find(currency); found != state->Changes.end())
        if (Apply(available, found->second.Debit, found->second.Credit, available) != Result::Success)
            return {};
    return available;
}

QueueResult ModifyGold(Player& player, std::int32_t amount, bool sendError)
{
    if (!player.GetAccountWalletState())
        return QueueResult::Legacy;
    if (!ResolvePending(player, true))
    {
        Recover(player);
        return QueueResult::Rejected;
    }
    Amount const debit = amount < 0 ? Amount(-std::int64_t(amount)) : 0;
    Amount const credit = amount > 0 ? Amount(amount) : 0;
    if (!debit && !credit)
        return QueueResult::Queued;
    if (credit && player.GetSession()->IsTrialAccount())
    {
        auto const cap = sWorld->getIntConfig(CONFIG_TRIAL_MONEY_CAP);
        auto held = ReadGold(player);
        if (!held || (cap && (credit > cap || *held > cap - credit)))
        {
            if (sendError)
                player.SendEquipError(EQUIP_ERR_TOO_MUCH_GOLD, nullptr, nullptr);
            return QueueResult::Rejected;
        }
    }
    auto result = QueueCurrency(player, 0, debit, credit);
    if (result == QueueResult::Rejected && sendError)
        player.SendEquipError(credit ? EQUIP_ERR_TOO_MUCH_GOLD : EQUIP_ERR_NOT_ENOUGH_MONEY, nullptr, nullptr);
    return result;
}

bool AppendPending(Player& player, CharacterDatabaseTransaction const& transaction, bool physicalPersisted)
{
    if (IsPendingHeld(player))
    {
        if (transaction)
            transaction->Invalidate();
        return false;
    }
    auto reject = [&]() { if (transaction) transaction->Invalidate(); return Recover(player); };
    auto state = player.GetAccountWalletState();
    if (!state)
        return true;
    if (!transaction || !transaction->IsValid() || player.RequiresWalletRecovery())
        return reject();
    if (state->TransactionRef.lock() == transaction)
        return state->Changes.empty() || reject();
    if (!ResolvePending(player, true))
        return reject();
    if (state->Changes.empty())
        return true;
    if ((!physicalPersisted && (state->Pending.Reserve.PhysicalDebit || state->Pending.Reserve.PhysicalCredit)) ||
        !AppendCheckout(transaction, state->Pending) ||
        !AppendPhysicalOwnershipGuard(transaction, state->Pending))
        return reject();
    state->InFlight = std::move(state->Pending);
    state->Changes.clear();
    state->Reserve = {};
    state->ReserveSteps.clear();
    state->Completion = transaction->ObserveCompletion();
    state->TransactionRef = transaction;
    return true;
}

bool IsPendingHeld(Player const& player)
{
    auto state = player.GetAccountWalletState();
    return state && state->Holds;
}

bool HoldPending(Player& player)
{
    auto state = player.GetAccountWalletState();
    if (!state || !ResolvePending(player, true) || state->Holds == std::numeric_limits<std::uint32_t>::max())
        return false;
    ++state->Holds;
    return true;
}

void ReleasePending(Player& player)
{
    auto state = player.GetAccountWalletState();
    if (state && state->Holds)
        --state->Holds;
}

bool FlushPending(Player& player)
{
    if (IsPendingHeld(player))
        return false;
    auto state = player.GetAccountWalletState();
    if (!state)
        return true;
    if (!ResolvePending(player, true))
        return Recover(player);
    if (!state->Changes.empty())
        player.SaveToDB(false, false);
    if (!state->Changes.empty())
        return Recover(player);
    return ResolvePending(player, true);
}

bool RefreshGoldProjection(Player& player)
{
    auto state = player.GetAccountWalletState();
    if (!state)
        return true;
    if (!ResolvePending(player, false))
        return false;
    auto amount = ReadGold(player);
    if (!amount)
        return false;
    std::uint32_t const projection = std::uint32_t(std::min<Amount>(*amount, MAX_MONEY_AMOUNT));
    player.SetUInt32Value(PLAYER_FIELD_COINAGE, projection);
    if (state->Changes.empty() && !state->Holds && state->GoldEffectsProjection != projection)
    {
        state->GoldEffectsProjection = projection;
        player.UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_HIGHEST_GOLD_VALUE_OWNED);
        player.MoneyChanged(projection);
    }
    return true;
}

bool HasGold(Player const& player, Amount amount)
{
    auto state = player.GetAccountWalletState();
    if (!state)
        return player.GetUInt32Value(PLAYER_FIELD_COINAGE) >= amount;
    if (!ResolvePending(const_cast<Player&>(player), true))
        return false;
    auto held = ReadGold(player);
    return held && *held >= amount;
}

bool BeforeExternalSettlement(std::uint32_t account)
{
    if (preparingPending)
        return true;
    auto* session = sWorldSessionMgr->FindSession(account);
    auto* player = session ? session->GetPlayer() : nullptr;
    return !player || !player->GetAccountWalletState() || FlushPending(*player);
}
}
