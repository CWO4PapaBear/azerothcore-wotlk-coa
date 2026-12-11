#include "adapter.h"
#include <iostream>
#include <thread>
#include <chrono>

Area52::Wallet::Amount Physical = 0;
Area52::Wallet::Amount Reserved = 0;
namespace Area52::Wallet
{
bool RefreshNativeCurrencies(Player&) { return true; }
CheckoutResult PrepareOrderedSettlement(std::uint32_t realmId, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, std::vector<ReserveStep> const& steps)
{
    Checkout checkout;
    auto result = PrepareSettlement(realmId, account, changes, checkout);
    if (result != CheckoutResult::Ready)
        return result;
    ReserveSequencePlan sequence;
    if (!PlanBoundReserveSequence(Fixture::Value(account, BazaarToken), Physical, Reserved, 0, steps, true, sequence))
        return CheckoutResult::Rejected;
    checkout.Reserve = sequence.Reserve;
    checkout.ReserveSequence = sequence;
    output = std::move(checkout);
    return CheckoutResult::Ready;
}
}

void TransactionBase::Cleanup() { m_queries.clear(); }
void TransactionBase::Append(std::string_view sql) { m_queries.push_back(std::string(sql)); }
void TransactionBase::AppendPreparedStatement(PreparedStatementBase*) { m_queries.push_back("prepared"); }

std::shared_ptr<Rows> Database::Query(Statement* statement)
{
    if (Fixture::QueryUnavailable)
        return {};
    auto result = std::make_shared<Rows>();
    for (auto const& [currency, balance] : Fixture::Balances[{statement->Realm, statement->Account}])
        result->Values.push_back({Field{0}, Field{currency}, Field{balance.Value}});
    if (result->Values.empty())
        result->Values.push_back({Field{1}, Field{0}, Field{0}});
    return result;
}

namespace Area52::Wallet
{
bool IsSharedItemCurrency(std::uint32_t currency) { return Fixture::SharedItems.count(currency) != 0; }
void NotifyWalletChanged(WorldSession& session) { ++session.Notifications; assert(RefreshGoldProjection(*session.Owner)); }
CheckoutResult PrepareSettlement(std::uint32_t realmId, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, ReserveRequest request)
{
    if (!BeforeExternalSettlement(account))
        return CheckoutResult::Rejected;
    auto found = Fixture::Balances.find({realmId, account});
    if (found == Fixture::Balances.end())
        return CheckoutResult::Legacy;
    Checkout candidate;
    candidate.Realm = realmId;
    candidate.Account = account;
    candidate.Operation = std::to_string(++Fixture::Operations);
    if (PlanOperation(found->second, changes, {}, candidate.Plan) != OperationResult::Ready)
        return CheckoutResult::Rejected;
    candidate.Reserve.Intent = request.Intent;
    candidate.Reserve.PhysicalDebit = request.PhysicalDebit;
    candidate.Reserve.PhysicalCredit = request.PhysicalCredit;
    candidate.Reserve.BoundCredit = request.BoundCredit;
    output = std::move(candidate);
    return CheckoutResult::Ready;
}
bool AppendCheckout(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    if (!transaction || Fixture::RejectAppend)
        return false;
    transaction->Append("wallet");
    Fixture::Appended[transaction.get()].push_back(checkout);
    return true;
}
bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    if (!transaction || !transaction->IsValid())
        return false;
    if (!checkout.Reserve.Active)
        return true;
    if (checkout.ReserveSequence && !ValidateBoundReserveSequence(*checkout.ReserveSequence))
        return false;
    transaction->Append("physical ownership guard");
    return true;
}
SettlementResult ResolveSettlement(Checkout const& checkout, bool acknowledged)
{
    if (Fixture::ReceiptUnavailable)
        return SettlementResult::Unresolved;
    auto key = std::make_tuple(checkout.Realm, checkout.Account, checkout.Operation);
    auto found = Fixture::Receipts.find(key);
    if (found == Fixture::Receipts.end())
        return acknowledged ? SettlementResult::Unresolved : SettlementResult::Rejected;
    std::vector<Mutation> requested;
    for (auto const& row : checkout.Plan.Rows)
        requested.push_back(row.Change);
    OperationPlan ignored;
    return PlanOperation({}, requested, found->second, ignored) == OperationResult::AlreadyCommitted ?
        SettlementResult::Committed : SettlementResult::Unresolved;
}
}

void Player::SaveToDB(bool, bool)
{
    ++Saves;
    if (SkipSave || Recovery)
        return;
    auto transaction = Fixture::Begin();
    transaction->Append("player inventory save");
    Fixture::PlayerSaves[transaction.get()] = {realm.Id.Realm, Session.Account};
    if (Area52::Wallet::AppendPending(*this, transaction))
        Fixture::Commit(transaction, SaveSucceeds, SaveAcknowledged);
}

int main()
{
    using namespace Area52::Wallet;
    using namespace Fixture;
    int cases = 0;
    auto initialize = [](Player& player)
    {
        assert(InitializePending(player));
        assert(player.State);
    };
    {
        Reset();
        auto transaction = Begin();
        auto first = transaction->ObserveCompletion();
        auto second = transaction->ObserveCompletion();
        assert(first.wait_for(std::chrono::seconds(0)) == std::future_status::timeout);
        transaction->Complete(true);
        transaction->Complete(false);
        assert(first.get() && second.get());
        auto abandoned = Begin()->ObserveCompletion();
        assert(!abandoned.get());
        ++cases;
    }
    {
        Reset(); Seed(7, 5000000000ULL);
        Player player(7); initialize(player);
        assert(player.Gold == MAX_MONEY_AMOUNT);
        assert(HasGold(player, 4000000000ULL));
        assert(!HasGold(player, 5000000001ULL));
        assert(ModifyGold(player, -200, true) == QueueResult::Queued);
        assert(Value(7) == 5000000000ULL && player.Gold == MAX_MONEY_AMOUNT);
        assert(ReadAvailableCurrency(player, 0) == 4999999800ULL);
        assert(QueueCurrency(player, 777, 3, 0) == QueueResult::Queued);
        assert(ReadAvailableCurrency(player, 777) == 7);
        assert(Value(7, 777) == 10 && Commits == 0 && player.Saves == 0);
        auto transaction = Begin();
        transaction->Append("inventory rows");
        PlayerSaves[transaction.get()] = {52, 7};
        assert(AppendPending(player, transaction));
        assert(AppendPending(player, transaction));
        assert(transaction->GetSize() == 2 && Appended[transaction.get()].size() == 1);
        assert(!ResolvePending(player, false));
        assert(!RefreshGoldProjection(player));
        assert(!player.Recovery && player.Session.Notifications == 0);
        assert(Commit(transaction));
        assert(ResolvePending(player, false));
        assert(player.Session.Notifications == 1 && SavedPlayers.at({52, 7}) == 1);
        assert(Value(7) == 4999999800ULL && Value(7, 777) == 7);
        assert(ResolvePending(player, false) && player.Session.Notifications == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueueCurrencies(player, {{0, 100, 0}, {777, 0, 4}}) == QueueResult::Queued);
        auto previous = player.State->Changes;
        assert(QueueCurrencies(player, {{0, 50, 0}, {777, 999, 0}}) == QueueResult::Rejected);
        assert(player.State->Changes == previous && player.Gold == 900);
        auto transaction = Begin(); transaction->Append("inventory rows");
        PlayerSaves[transaction.get()] = {52, 7};
        assert(AppendPending(player, transaction));
        assert(!Commit(transaction, false));
        assert(!ResolvePending(player, false));
        assert(player.Recovery && player.Session.Kicks == 1 && player.Session.Notifications == 0);
        assert(Value(7) == 1000 && Value(7, 777) == 10 && Receipts.empty() && SavedPlayers.empty());
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(ModifyGold(player, -25, false) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        assert(Commit(transaction, true, false));
        assert(ResolvePending(player, true));
        assert(!player.Recovery && Value(7) == 975 && Receipts.size() == 1);
        assert(player.Session.Notifications == 1);
        assert(FlushPending(player) && Commits == 1 && player.Saves == 0);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(ModifyGold(player, -25, false) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        assert(Commit(transaction)); ReceiptUnavailable = true;
        assert(!ResolvePending(player, false));
        assert(player.Recovery && player.Session.Notifications == 0 && Value(7) == 975);
        assert(!FlushPending(player) && Commits == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(ModifyGold(player, 25, false) == QueueResult::Queued);
        player.SkipSave = true;
        assert(!FlushPending(player));
        assert(player.Saves == 1 && !player.State->Changes.empty() && Value(7) == 1000 && Commits == 0);
        assert(player.Recovery && player.Session.Kicks == 1);
        player.SkipSave = false;
        assert(!FlushPending(player) && Value(7) == 1000 && Commits == 0);
        Player reloaded(7); initialize(reloaded);
        assert(reloaded.Gold == 1000 && reloaded.State->Changes.empty());
        assert(ModifyGold(reloaded, 10, false) == QueueResult::Queued && FlushPending(reloaded));
        assert(Value(7) == 1010 && SavedPlayers.at({52, 7}) == 1 && Commits == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000); Seed(8, 50); Seed(7, 900, 53);
        Player first(7), sameAccount(7), other(8);
        initialize(first); initialize(sameAccount); initialize(other);
        assert(ModifyGold(first, -100, false) == QueueResult::Queued);
        assert(FlushPending(first));
        assert(ReadAvailableCurrency(sameAccount, 0) == 900);
        assert(ReadAvailableCurrency(other, 0) == 50);
        assert(Value(7, 0, 53) == 900);
        realm.Id.Realm = 53;
        Player otherRealm(7); initialize(otherRealm);
        assert(ModifyGold(otherRealm, 20, false) == QueueResult::Queued && FlushPending(otherRealm));
        assert(Value(7, 0, 52) == 900 && Value(7, 0, 53) == 920);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player first(7), stale(7); initialize(first); initialize(stale);
        assert(ModifyGold(first, -100, false) == QueueResult::Queued);
        assert(ModifyGold(stale, -200, false) == QueueResult::Queued);
        assert(FlushPending(first));
        assert(!FlushPending(stale));
        assert(stale.Recovery && Value(7) == 900 && Receipts.size() == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueueCurrency(player, 123456, 0, 5) == QueueResult::Legacy);
        assert(!UsesSharedCurrency(player, 123456) && !ReadAvailableCurrency(player, 123456));
        assert(QueueCurrency(player, 777, 0, 5) == QueueResult::Queued);
        assert(ReadAvailableCurrency(player, 777) == 15);
        assert(QueueCurrency(player, 975001, 1, 0) == QueueResult::Queued);
        assert(FlushPending(player) && Value(7, 777) == 15);
        QueryUnavailable = true;
        assert(!ReadAvailableCurrency(player, 777));
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        SessionsValue.Values[7] = player.GetSession();
        assert(ModifyGold(player, 10, false) == QueueResult::Queued);
        assert(BeforeExternalSettlement(7));
        assert(Value(7) == 1010 && Commits == 1);
        assert(ModifyGold(player, 10, false) == QueueResult::Queued);
        player.SkipSave = true;
        assert(!BeforeExternalSettlement(7));
        assert(Value(7) == 1010 && Commits == 1);
        assert(BeforeExternalSettlement(8));
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(ModifyGold(player, 10, false) == QueueResult::Queued);
        RejectAppend = true;
        auto transaction = Begin();
        transaction->Append("earlier inventory state");
        PlayerSaves[transaction.get()] = {52, 7};
        assert(!AppendPending(player, transaction));
        assert(!transaction->IsValid() && player.Recovery && Value(7) == 1000 && Commits == 0);
        assert(!Commit(transaction) && SavedPlayers.empty() && Value(7) == 1000);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueuePhysicalReserve(player, 0, 10, 5) == QueueResult::Queued);
        assert(player.State->Reserve.PhysicalCredit == 10);
        assert(QueuePhysicalReserve(player, 1, 0, 0) == QueueResult::Queued);
        assert(!player.Recovery && Value(7) == 1000 && Commits == 0);
        assert(player.State->Pending.Reserve.PhysicalCredit == 9 && FlushPending(player));
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueueCurrency(player, 777, 5, 0) == QueueResult::Queued);
        assert(QueueCurrency(player, 777, 0, 5) == QueueResult::Queued);
        assert(ReadAvailableCurrency(player, 777) == 10);
        assert(FlushPending(player) && Value(7, 777) == 10);
        Player legacy(8);
        assert(InitializePending(legacy) && !legacy.State);
        assert(ModifyGold(legacy, 10, false) == QueueResult::Legacy);
        assert(QueueCurrency(legacy, 777, 0, 5) == QueueResult::Legacy);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(ModifyGold(player, 10, false) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        auto const before = std::chrono::steady_clock::now();
        assert(QueueCurrency(player, 777, 0, 2) == QueueResult::Rejected);
        assert(std::chrono::steady_clock::now() - before >= std::chrono::seconds(4));
        assert(player.Recovery && player.Session.Kicks == 1 && player.Session.Notifications == 0);
        assert(!Commit(transaction, false));
        assert(Value(7) == 1000 && Value(7, 777) == 10);
        ++cases;
    }
    {
        Reset(); Seed(7, MaximumBalance);
        Player player(7); initialize(player);
        assert(ModifyGold(player, 1, true) == QueueResult::Rejected);
        assert(player.State->Changes.empty() && player.Errors == 1 && Value(7) == MaximumBalance);
        assert(ModifyGold(player, std::numeric_limits<std::int32_t>::min(), false) == QueueResult::Queued);
        assert(ReadAvailableCurrency(player, 0) == MaximumBalance - 2147483648ULL);
        assert(FlushPending(player) && Value(7) == MaximumBalance - 2147483648ULL);
        ++cases;
    }
    {
        Reset(); Seed(7, 90);
        Player player(7); player.Session.Trial = true; initialize(player);
        WorldValue.TrialCap = 100;
        assert(ModifyGold(player, 10, true) == QueueResult::Queued);
        assert(ModifyGold(player, 1, true) == QueueResult::Rejected);
        assert(player.Errors == 1 && player.Gold == 100 && Value(7) == 90);
        assert(FlushPending(player) && Value(7) == 100);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueuePhysicalReserve(player, 0, 10, 5) == QueueResult::Queued);
        assert(ModifyGold(player, 15, false) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        auto const& queued = Appended[transaction.get()].front();
        assert(queued.Reserve.PhysicalCredit == 10 && queued.Reserve.BoundCredit == 5);
        assert(queued.Reserve.Intent == ReserveIntent::Spend && queued.Plan.Rows.front().Change.Credit == 15);
        assert(Commit(transaction) && ResolvePending(player, false) && Value(7) == 1015);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player disabled(7); ConfigValue.Enabled = false;
        assert(InitializePending(disabled) && !disabled.State);
        ConfigValue.Enabled = true;
        Player bot(7); bot.Session.Bot = true;
        assert(InitializePending(bot) && !bot.State);
        Player otherMode(7); otherMode.Applicable = false;
        assert(InitializePending(otherMode) && !otherMode.State);
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        SessionsValue.Values[7] = player.GetSession();
        assert(HoldPending(player) && HoldPending(player));
        assert(QueueCurrency(player, 777, 0, 3) == QueueResult::Queued);
        auto changes = player.State->Changes;
        assert(IsPendingHeld(player) && !FlushPending(player) && !BeforeExternalSettlement(7));
        assert(!player.Recovery && player.Saves == 0 && Commits == 0);
        auto transaction = Begin(); transaction->Append("inventory rows");
        assert(!AppendPending(player, transaction) && !transaction->IsValid());
        assert(!player.Recovery && player.State->Changes == changes);
        ReleasePending(player);
        assert(IsPendingHeld(player) && !FlushPending(player));
        ReleasePending(player);
        assert(!IsPendingHeld(player) && FlushPending(player));
        assert(Value(7, 777) == 13 && Commits == 1 && !player.Recovery);
        ReleasePending(player);
        assert(!IsPendingHeld(player));
        ++cases;
    }
    {
        Reset(); Seed(7, 1000);
        Player player(7); initialize(player);
        assert(QueueCurrency(player, 777, 0, 3) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        assert(Commit(transaction));
        assert(HoldPending(player) && player.Session.Notifications == 1);
        assert(player.State->Holds == 1 && !player.State->Completion.valid());
        ReleasePending(player);
        player.State->Holds = std::numeric_limits<std::uint32_t>::max();
        assert(!HoldPending(player));
        assert(player.State->Holds == std::numeric_limits<std::uint32_t>::max());
        ++cases;
    }
    {
        Reset(); Seed(7, 100);
        Player player(7); initialize(player);
        assert(player.GoldEvents == std::vector<std::uint32_t>{100} && player.GoldAchievements == 1);
        assert(ModifyGold(player, 50, false) == QueueResult::Queued);
        assert(player.Gold == 150 && player.GoldEvents.size() == 1);
        assert(HoldPending(player) && RefreshGoldProjection(player));
        assert(player.GoldEvents.size() == 1); ReleasePending(player);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        assert(Commit(transaction));
        unsigned grants = 0;
        player.OnMoneyChanged = [&](Player& changed, std::uint32_t value)
        {
            assert(!changed.State->Completion.valid() && changed.State->Changes.empty());
            assert(changed.State->InFlight.Operation.empty());
            if (value == 160)
                return;
            assert(value == 150);
            ++grants;
            assert(QueueCurrency(changed, 777, 0, 7) == QueueResult::Queued);
            assert(ModifyGold(changed, 10, false) == QueueResult::Queued);
            changed.SaveToDB(false, false);
        };
        assert(ResolvePending(player, true));
        assert(grants == 1 && Value(7, 777) == 17 && player.State->Completion.valid());
        assert(player.GoldEvents.size() == 2 && player.GoldAchievements == 2);
        assert((player.AchievementGold == std::vector<std::uint32_t>{100, 150}));
        assert(ResolvePending(player, true) && grants == 1 && !player.State->Completion.valid());
        assert(RefreshGoldProjection(player) && grants == 1 && player.GoldEvents.size() == 3);
        assert((player.AchievementGold == std::vector<std::uint32_t>{100, 150, 160}));
        ++cases;
    }
    {
        Reset(); Seed(7, 5000000000ULL);
        Player player(7); initialize(player);
        assert(player.GoldEvents == std::vector<std::uint32_t>{MAX_MONEY_AMOUNT});
        assert(ModifyGold(player, 50, false) == QueueResult::Queued && FlushPending(player));
        assert(Value(7) == 5000000050ULL && player.GoldEvents.size() == 1 && player.GoldAchievements == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 100);
        Player player(7); initialize(player);
        assert(ModifyGold(player, 50, false) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        assert(!Commit(transaction, false) && !ResolvePending(player, true));
        assert(player.Recovery && player.GoldEvents.size() == 1 && player.GoldAchievements == 1);
        ++cases;
    }
    {
        Reset(); Seed(7, 90);
        Player player(7); player.Session.Trial = true; initialize(player);
        WorldValue.TrialCap = 100;
        assert(ModifyGold(player, 10, true) == QueueResult::Queued);
        auto transaction = Begin(); assert(AppendPending(player, transaction));
        std::thread worker([transaction]() {
            std::this_thread::sleep_for(std::chrono::milliseconds(50));
            assert(Commit(transaction));
        });
        auto result = ModifyGold(player, 1, true);
        worker.join();
        assert(result == QueueResult::Rejected);
        assert(Value(7) == 100 && player.Errors == 1 && player.State->Changes.empty());
        ++cases;
    }
    std::cout << "PASS " << cases << " actual pending-route/transaction-observer adapter groups; "
              << "atomic save, receipts, projection, isolation, unready and failed completion, skipped save, "
              << "native planner, untagged Legacy and fail-closed physical request sequences\n";
}
