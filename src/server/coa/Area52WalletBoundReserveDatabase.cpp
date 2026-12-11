#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletCheckout.h"
#include "Area52WalletSettlement.h"
#include "AscensionBazaarTokenReserve.h"
#include "DatabaseEnv.h"
#include "QueryResult.h"
#include <algorithm>

namespace Area52::Wallet
{
namespace
{
bool ValidateOrderedCheckout(Checkout const& checkout)
{
    if (!checkout.ReserveSequence || !ValidateBoundReserveSequence(*checkout.ReserveSequence) ||
        checkout.ReserveSequence->Reserve != checkout.Reserve)
        return false;
    auto const& expected = checkout.ReserveSequence->Wallet;
    bool found = false;
    for (auto const& row : checkout.Plan.Rows)
        if (row.Change.Currency == BazaarToken)
        {
            if (found || row.Change != expected || row.Before.Value != checkout.Reserve.WalletBefore)
                return false;
            found = true;
        }
    return found || (!expected.Debit && !expected.Credit);
}
}

bool PrepareBoundReserveSequence(Checkout& checkout, std::vector<ReserveStep> const& steps)
{
    Amount wallet = 0;
    bool found = false;
    for (auto const& row : checkout.Plan.Rows)
        if (row.Change.Currency == BazaarToken)
        {
            wallet = row.Before.Value;
            found = true;
        }
    if (!found)
    {
        auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_BALANCES_SYNC);
        statement->SetData(0, checkout.Realm);
        statement->SetData(1, checkout.Account);
        auto rows = CharacterDatabase.Query(statement);
        if (!rows)
            return false;
        do
        {
            auto* fields = rows->Fetch();
            if (!fields[0].Get<Amount>() && fields[1].Get<Amount>() == BazaarToken)
                wallet = fields[2].Get<Amount>();
        } while (rows->NextRow());
    }
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_RESERVE);
    statement->SetData(0, checkout.Realm);
    statement->SetData(1, checkout.Account);
    auto rows = CharacterDatabase.Query(statement);
    if (!rows)
        return false;
    auto* fields = rows->Fetch();
    Amount physical;
    if (!Parse(fields[2].Get<std::string_view>(), physical))
        return false;
    ReserveSequencePlan sequence;
    if (!PlanBoundReserveSequence(wallet, physical, fields[0].Get<Amount>(),
        fields[1].Get<Amount>(), steps, AscensionBazaarTokenReserve::IsEnabled(), sequence))
        return false;
    checkout.Reserve = sequence.Reserve;
    checkout.ReserveSequence = std::move(sequence);
    return ValidateOrderedCheckout(checkout);
}

CheckoutResult PrepareDeletedCharacterReserve(std::uint32_t realm, std::uint32_t account,
    std::uint32_t character, Checkout& checkout)
{
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_DELETED_CHARACTER_TOKENS);
    statement->SetData(0, character);
    statement->SetData(1, character);
    statement->SetData(2, account);
    statement->SetData(3, character);
    statement->SetData(4, account);
    auto result = CharacterDatabase.Query(statement);
    if (!result)
        return CheckoutResult::Unavailable;
    Amount removed;
    Amount returned;
    if (!Parse(result->Fetch()[0].Get<std::string_view>(), removed) ||
        !Parse(result->Fetch()[1].Get<std::string_view>(), returned))
        return CheckoutResult::Unavailable;
    if (returned > removed)
        return CheckoutResult::Rejected;
    if (!returned)
        return PrepareSettlement(realm, account, {{0, 0, 0}}, checkout, {ReserveIntent::Deletion, 0, removed, 0});
    std::vector<ReserveStep> steps{{ReserveIntent::Transfer, 0, 0, 0, returned, 0}};
    if (removed > returned)
        steps.push_back({ReserveIntent::Deletion, 0, 0, 0, removed - returned, 0});
    return PrepareOrderedSettlement(realm, account, {{0, 0, 0}}, checkout, steps);
}

bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    auto const& plan = checkout.Reserve;
    if (!plan.Active)
        return true;
    Amount after;
    if (!transaction || plan.Held < plan.WalletBefore ||
        Apply(plan.Held - plan.WalletBefore, plan.PhysicalDebit, plan.PhysicalCredit, after) != Result::Success)
        return false;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_PHYSICAL_OWNERSHIP_GUARD);
    statement->SetData(0, checkout.Realm);
    statement->SetData(1, checkout.Account);
    statement->SetData(2, checkout.Operation);
    statement->SetData(3, after);
    statement->SetData(4, checkout.Realm);
    statement->SetData(5, checkout.Account);
    statement->SetData(6, after);
    transaction->Append(statement);
    return true;
}

bool PrepareBoundReserve(Checkout& checkout, ReserveRequest request)
{
    for (auto const& row : checkout.Plan.Rows)
        if (row.Change.Currency == BazaarToken)
        {
            auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_RESERVE);
            statement->SetData(0, checkout.Realm);
            statement->SetData(1, checkout.Account);
            auto result = CharacterDatabase.Query(statement);
            if (!result)
                return false;
            auto* fields = result->Fetch();
            Amount physical;
            if (!Parse(fields[2].Get<std::string_view>(), physical))
                return false;
            return PlanBoundReserve(row.Before.Value, physical, fields[0].Get<Amount>(),
                fields[1].Get<Amount>(), row.Change.Debit, row.Change.Credit, request,
                AscensionBazaarTokenReserve::IsEnabled(), checkout.Reserve);
        }
    if (!request.BoundCredit && !request.PhysicalDebit && !request.PhysicalCredit &&
        request.Intent != ReserveIntent::Deletion)
        return true;
    auto* balanceStatement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_WALLET_BALANCES_SYNC);
    balanceStatement->SetData(0, checkout.Realm);
    balanceStatement->SetData(1, checkout.Account);
    auto balances = CharacterDatabase.Query(balanceStatement);
    if (!balances)
        return false;
    Amount wallet = 0;
    do
    {
        auto* fields = balances->Fetch();
        if (!fields[0].Get<Amount>() && fields[1].Get<Amount>() == BazaarToken)
            wallet = fields[2].Get<Amount>();
    } while (balances->NextRow());
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_RESERVE);
    statement->SetData(0, checkout.Realm);
    statement->SetData(1, checkout.Account);
    auto result = CharacterDatabase.Query(statement);
    if (!result)
        return false;
    auto* fields = result->Fetch();
    Amount physical;
    if (!Parse(fields[2].Get<std::string_view>(), physical))
        return false;
    return PlanBoundReserve(wallet, physical, fields[0].Get<Amount>(), fields[1].Get<Amount>(),
        0, 0, request, AscensionBazaarTokenReserve::IsEnabled(), checkout.Reserve);
}

bool AppendBoundReserve(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    auto const& plan = checkout.Reserve;
    if (!plan.Active)
    {
        if (checkout.ReserveSequence)
            return false;
        for (auto const& row : checkout.Plan.Rows)
            if (row.Change.Currency == BazaarToken)
                return false;
        return true;
    }
    if (!transaction)
        return false;
    if (checkout.ReserveSequence)
    {
        if (!ValidateOrderedCheckout(checkout))
            return false;
    }
    else
    {
        if (!transaction || plan.Revision == MaximumBalance || plan.Consumed > plan.Before ||
            plan.BoundCredit > MaximumBalance - (plan.Before - plan.Consumed) ||
            plan.After != plan.Before - plan.Consumed + plan.BoundCredit)
            return false;
        bool matched = false;
        for (auto const& row : checkout.Plan.Rows)
            if (row.Change.Currency == BazaarToken)
            {
                BoundReservePlan checked;
                if (matched || plan.Held < row.Before.Value ||
                    !PlanBoundReserve(row.Before.Value, plan.Held - row.Before.Value, plan.Before, plan.Revision,
                        row.Change.Debit, row.Change.Credit,
                        {plan.Intent, plan.BoundCredit, plan.PhysicalDebit, plan.PhysicalCredit}, plan.Enforced, checked) ||
                    checked != plan)
                    return false;
                matched = true;
            }
        if (!matched)
        {
            BoundReservePlan checked;
            if ((!plan.PhysicalDebit && !plan.PhysicalCredit && plan.Intent != ReserveIntent::Deletion) ||
                plan.Held < plan.WalletBefore ||
                !PlanBoundReserve(plan.WalletBefore, plan.Held - plan.WalletBefore, plan.Before, plan.Revision,
                    0, 0, {plan.Intent, plan.BoundCredit, plan.PhysicalDebit, plan.PhysicalCredit}, plan.Enforced, checked) ||
                checked != plan)
                return false;
        }
    }
    auto* record = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_BOUND_RESERVE_OPERATION);
    record->SetData(0, checkout.Realm);
    record->SetData(1, checkout.Account);
    record->SetData(2, checkout.Operation);
    record->SetData(3, plan.Before);
    record->SetData(4, plan.Revision);
    record->SetData(5, plan.After);
    record->SetData(6, checkout.Realm);
    record->SetData(7, checkout.Account);
    record->SetData(8, plan.Before);
    record->SetData(9, plan.Revision);
    record->SetData(10, plan.Consumed);
    record->SetData(11, plan.BoundCredit);
    record->SetData(12, static_cast<std::uint8_t>(plan.Intent));
    record->SetData(13, std::uint8_t(plan.Enforced));
    record->SetData(14, plan.PhysicalDebit);
    record->SetData(15, plan.PhysicalCredit);
    transaction->Append(record);
    auto* update = CharacterDatabase.GetPreparedStatement(CHAR_UPD_A52_BOUND_RESERVE);
    update->SetData(0, checkout.Realm);
    update->SetData(1, checkout.Account);
    update->SetData(2, checkout.Operation);
    transaction->Append(update);
    return true;
}

bool MatchBoundReserveReceipt(Checkout const& checkout)
{
    if (checkout.ReserveSequence && !ValidateOrderedCheckout(checkout))
        return false;
    auto const& plan = checkout.Reserve;
    if (!plan.Active)
        return true;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_RESERVE_RECEIPT);
    statement->SetData(0, checkout.Realm);
    statement->SetData(1, checkout.Account);
    statement->SetData(2, checkout.Operation);
    auto result = CharacterDatabase.Query(statement);
    if (!result)
        return false;
    auto* fields = result->Fetch();
    return fields[0].Get<Amount>() == plan.Before && fields[1].Get<Amount>() == plan.Revision &&
        fields[2].Get<Amount>() == plan.After && fields[3].Get<Amount>() == plan.Consumed &&
        fields[4].Get<Amount>() == plan.BoundCredit &&
        fields[5].Get<std::uint8_t>() == static_cast<std::uint8_t>(plan.Intent) &&
        fields[6].Get<std::uint8_t>() == std::uint8_t(plan.Enforced) &&
        fields[7].Get<Amount>() == plan.PhysicalDebit && fields[8].Get<Amount>() == plan.PhysicalCredit;
}

bool AppendBoundRefund(CharacterDatabaseTransaction const& transaction, std::uint32_t item,
    Checkout const& checkout, Amount share)
{
    if (!transaction || !item || !checkout.Realm || !checkout.Account || checkout.ReserveSequence ||
        !ValidOperationId(checkout.Operation) || share > checkout.Reserve.Consumed)
        return false;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_BOUND_REFUND);
    statement->SetData(0, item);
    statement->SetData(1, checkout.Realm);
    statement->SetData(2, checkout.Account);
    statement->SetData(3, checkout.Operation);
    statement->SetData(4, share);
    transaction->Append(statement);
    return true;
}

bool MatchBoundReserveReplay(std::uint32_t realm, std::uint32_t account, std::string const& operation,
    std::vector<Mutation> const& changes, ReserveRequest request)
{
    Amount debit = request.PhysicalDebit;
    Amount credit = request.PhysicalCredit;
    bool expected = debit || credit || request.Intent == ReserveIntent::Deletion;
    for (auto const& change : changes)
        if (change.Currency == BazaarToken)
        {
            if (Apply(debit, 0, change.Debit, debit) != Result::Success ||
                Apply(credit, 0, change.Credit, credit) != Result::Success)
                return false;
            expected = true;
        }
    if (request.Intent == ReserveIntent::ClaimEscrow &&
        (request.BoundCredit || request.PhysicalCredit || debit != request.PhysicalDebit ||
            (request.PhysicalDebit && request.PhysicalDebit != credit)))
        return false;
    if (!expected)
        return !request.BoundCredit;
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_RESERVE_RECEIPT);
    statement->SetData(0, realm);
    statement->SetData(1, account);
    statement->SetData(2, operation);
    auto result = CharacterDatabase.Query(statement);
    if (!result)
        return false;
    auto* fields = result->Fetch();
    Amount const before = fields[0].Get<Amount>();
    bool const enforced = fields[6].Get<std::uint8_t>() != 0;
    Amount const consumed = ((enforced && request.Intent == ReserveIntent::Spend) ||
        request.Intent == ReserveIntent::Deletion) ? std::min(before, debit) : 0;
    Amount const boundCredit = enforced ? request.BoundCredit : 0;
    Amount after;
    return request.BoundCredit <= credit && Apply(before, consumed, boundCredit, after) == Result::Success &&
        fields[2].Get<Amount>() == after && fields[3].Get<Amount>() == consumed &&
        fields[4].Get<Amount>() == boundCredit &&
        fields[5].Get<std::uint8_t>() == static_cast<std::uint8_t>(request.Intent) &&
        fields[7].Get<Amount>() == (request.Intent == ReserveIntent::ClaimEscrow ? credit : request.PhysicalDebit) && fields[8].Get<Amount>() == request.PhysicalCredit;
}
}
