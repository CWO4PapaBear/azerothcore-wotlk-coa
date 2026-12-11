#include "Area52WalletRuntime.h"
#include "World.h"
#include "Area52WalletPending.h"
#include "Realm.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletSettlement.h"
#include "CryptoRandom.h"
#include "DatabaseEnv.h"
#include "QueryResult.h"
#include <array>
#include <set>

namespace Area52::Wallet
{
static CheckoutResult PrepareSettlementInternal(std::uint32_t realm, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, ReserveRequest request, std::vector<ReserveStep> const& steps)
{
    if (!RuntimeReady())
        return CheckoutResult::Unavailable;
    if (!RuntimeEnabled())
        return CheckoutResult::Legacy;
    if (realm == ::realm.Id.Realm && !BeforeExternalSettlement(account))
        return CheckoutResult::Unavailable;
    if (!steps.empty() && (request.Intent != ReserveIntent::Spend || request.BoundCredit ||
        request.PhysicalDebit || request.PhysicalCredit))
        return CheckoutResult::Rejected;
    std::map<std::uint32_t, Mutation> indexed;
    if (!realm || !account || !IndexMutations(changes, indexed))
        return CheckoutResult::Rejected;
    auto* marker = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_MIGRATION_SYNC);
    marker->SetData(0, realm);
    marker->SetData(1, account);
    auto migrated = CharacterDatabase.Query(marker);
    if (!migrated)
        return CheckoutResult::Unavailable;
    if (!migrated->Fetch()[0].Get<std::uint64_t>())
        return CheckoutResult::Legacy;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_BALANCES_SYNC);
    statement->SetData(0, realm);
    statement->SetData(1, account);
    auto rows = CharacterDatabase.Query(statement);
    if (!rows)
        return CheckoutResult::Unavailable;
    BalanceSnapshot balances;
    do
    {
        auto* fields = rows->Fetch();
        if (!fields[0].Get<std::uint64_t>())
            balances.emplace(static_cast<std::uint32_t>(fields[1].Get<std::uint64_t>()),
                Balance{fields[2].Get<std::uint64_t>(), fields[3].Get<std::uint64_t>()});
    } while (rows->NextRow());
    Checkout candidate;
    candidate.Realm = realm;
    candidate.Account = account;
    if (PlanOperation(balances, changes, {}, candidate.Plan) != OperationResult::Ready)
        return CheckoutResult::Rejected;
    std::array<std::uint8_t, 16> bytes;
    Acore::Crypto::GetRandomBytes(bytes);
    constexpr char digits[] = "0123456789abcdef";
    for (auto byte : bytes)
    {
        candidate.Operation += digits[byte >> 4];
        candidate.Operation += digits[byte & 15];
    }
    if (!(steps.empty() ? PrepareBoundReserve(candidate, request) :
        PrepareBoundReserveSequence(candidate, steps)))
        return CheckoutResult::Rejected;
    output = std::move(candidate);
    return CheckoutResult::Ready;
}

CheckoutResult PrepareSettlement(std::uint32_t realm, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, ReserveRequest request)
{
    return PrepareSettlementInternal(realm, account, changes, output, request, {});
}

CheckoutResult PrepareOrderedSettlement(std::uint32_t realm, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, std::vector<ReserveStep> const& steps)
{
    if (steps.empty())
        return CheckoutResult::Rejected;
    return PrepareSettlementInternal(realm, account, changes, output, {}, steps);
}

SettlementResult ResolveSettlement(Checkout const& checkout, bool acknowledged)
{
    if (!checkout.Realm || !checkout.Account || !ValidOperationId(checkout.Operation) || checkout.Plan.Rows.empty())
        return SettlementResult::Unresolved;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_RECEIPT_SYNC);
    statement->SetData(0, checkout.Realm);
    statement->SetData(1, checkout.Account);
    statement->SetData(2, checkout.Operation);
    auto rows = CharacterDatabase.Query(statement);
    if (!rows)
        return SettlementResult::Unresolved;
    std::vector<Mutation> receipt;
    do
    {
        auto* fields = rows->Fetch();
        if (!fields[0].Get<std::uint64_t>())
            receipt.push_back({static_cast<std::uint32_t>(fields[1].Get<std::uint64_t>()),
                fields[2].Get<std::uint64_t>(), fields[3].Get<std::uint64_t>()});
    } while (rows->NextRow());
    if (receipt.empty())
        return acknowledged ? SettlementResult::Unresolved : SettlementResult::Rejected;
    std::vector<Mutation> request;
    for (auto const& row : checkout.Plan.Rows)
        request.push_back(row.Change);
    OperationPlan ignored;
    return PlanOperation({}, request, receipt, ignored) == OperationResult::AlreadyCommitted &&
        MatchBoundReserveReceipt(checkout) ?
        SettlementResult::Committed : SettlementResult::Unresolved;
}

SettlementResult CommitSettlement(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    if (!transaction)
        return SettlementResult::Rejected;
    bool acknowledged = CharacterDatabase.AsyncCommitTransaction(transaction).m_future.get();
    return ResolveSettlement(checkout, acknowledged);
}

bool AppendSettlements(CharacterDatabaseTransaction const& transaction, std::vector<Checkout> const& checkouts)
{
    auto reject = [&]() { if (transaction) transaction->Invalidate(); return false; };
    if (!transaction || !transaction->IsValid() || checkouts.empty())
        return reject();
    std::map<std::pair<std::uint32_t, std::uint32_t>, Checkout const*> ordered;
    for (auto const& checkout : checkouts)
    {
        if (!checkout.Realm || !checkout.Account || !ValidOperationId(checkout.Operation) ||
            checkout.Plan.Rows.empty() || checkout.Realm != checkouts.front().Realm ||
            !ordered.emplace(std::make_pair(checkout.Realm, checkout.Account), &checkout).second)
            return reject();
        BalanceSnapshot balances;
        std::vector<Mutation> changes;
        for (auto const& row : checkout.Plan.Rows)
        {
            if (!balances.emplace(row.Change.Currency, row.Before).second)
                return reject();
            changes.push_back(row.Change);
        }
        OperationPlan verified;
        if (PlanOperation(balances, changes, {}, verified) != OperationResult::Ready ||
            verified.Rows != checkout.Plan.Rows)
            return reject();
    }
    for (auto const& [identity, checkout] : ordered)
        if (!AppendCheckout(transaction, *checkout))
            return reject();
    return true;
}

SettlementResult CommitSettlements(CharacterDatabaseTransaction const& transaction,
    std::vector<Checkout> const& checkouts)
{
    if (!transaction || checkouts.empty())
        return SettlementResult::Rejected;
    std::set<std::pair<std::uint32_t, std::uint32_t>> identities;
    for (auto const& checkout : checkouts)
        if (!checkout.Realm || !checkout.Account || !ValidOperationId(checkout.Operation) ||
            checkout.Plan.Rows.empty() || checkout.Realm != checkouts.front().Realm ||
            !identities.emplace(checkout.Realm, checkout.Account).second)
            return SettlementResult::Rejected;
    bool acknowledged = CharacterDatabase.AsyncCommitTransaction(transaction).m_future.get();
    bool committed = false;
    bool rejected = false;
    for (auto const& checkout : checkouts)
    {
        auto outcome = ResolveSettlement(checkout, acknowledged);
        if (outcome == SettlementResult::Unresolved)
            return outcome;
        committed |= outcome == SettlementResult::Committed;
        rejected |= outcome == SettlementResult::Rejected;
    }
    if (committed && rejected)
        return SettlementResult::Unresolved;
    return committed ? SettlementResult::Committed : SettlementResult::Rejected;
}
}
