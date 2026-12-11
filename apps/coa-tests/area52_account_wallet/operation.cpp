#include "Area52WalletOperation.h"
#include <cassert>

int main()
{
    using namespace Area52::Wallet;
    OperationPlan plan;
    std::map<std::uint32_t, Balance> balances{{0, {100, 8}}, {975001, {10, 2}}};
    std::vector<Mutation> request{{0, 75, 0}, {975001, 3, 0}};
    assert(PlanOperation(balances, request, {}, plan) == OperationResult::Ready);
    assert(plan.Rows.size() == 2 && plan.Rows[0].After.Value == 25);
    assert(plan.Rows[0].After.Revision == 9 && plan.Rows[1].After.Value == 7);
    auto const previous = plan.Rows;
    assert(PlanOperation(balances, {{0, 101, 0}}, {}, plan) == OperationResult::InsufficientFunds);
    assert(plan.Rows == previous);
    assert(PlanOperation(balances, {{0, 75, 0}, {975001, 11, 0}}, {}, plan) == OperationResult::InsufficientFunds);
    assert(plan.Rows == previous);
    assert(PlanOperation(balances, {{0, 1, 0}, {0, 1, 0}}, {}, plan) == OperationResult::InvalidRequest);
    assert(PlanOperation(balances, {}, {}, plan) == OperationResult::InvalidRequest);
    assert(PlanOperation(balances, {{383080, 0, 1}}, {}, plan) == OperationResult::InvalidRequest);
    assert(PlanOperation({{0, {MaximumBalance, 0}}}, {{0, 0, 1}}, {}, plan) == OperationResult::Overflow);
    assert(PlanOperation({{0, {10, MaximumBalance}}}, {{0, 1, 0}}, {}, plan) == OperationResult::RevisionExhausted);
    assert(PlanOperation({}, {{975001, 0, MaximumBalance}}, {}, plan) == OperationResult::Ready);
    assert(plan.Rows[0].After.Value == MaximumBalance);
    std::vector<Mutation> receipt{{975001, 3, 0}, {0, 75, 0}};
    assert(PlanOperation({}, request, receipt, plan) == OperationResult::AlreadyCommitted);
    assert(PlanOperation({}, {{0, 74, 0}, {975001, 3, 0}}, receipt, plan) == OperationResult::ReceiptConflict);
    assert(PlanOperation({}, request, {{0, 75, 0}}, plan) == OperationResult::ReceiptConflict);
    assert(PlanOperation({}, request, {{0, 75, 0}, {0, 75, 0}}, plan) == OperationResult::ReceiptConflict);
    assert(plan.Rows[0].After.Value == MaximumBalance);
}
