#ifndef AREA52_WALLET_OPERATION_H
#define AREA52_WALLET_OPERATION_H

#include "Area52WalletConsolidation.h"

namespace Area52::Wallet
{
struct Balance
{
    Amount Value;
    std::uint64_t Revision;
    bool operator==(Balance const&) const = default;
};

struct Mutation
{
    std::uint32_t Currency;
    Amount Debit;
    Amount Credit;
    bool operator==(Mutation const&) const = default;
};

struct PlannedRow
{
    Mutation Change;
    Balance Before;
    Balance After;
    bool operator==(PlannedRow const&) const = default;
};

struct OperationPlan
{
    std::vector<PlannedRow> Rows;
};

enum class OperationResult
{
    Ready,
    AlreadyCommitted,
    InvalidRequest,
    ReceiptConflict,
    InsufficientFunds,
    Overflow,
    RevisionExhausted
};

inline bool IndexMutations(std::vector<Mutation> const& input, std::map<std::uint32_t, Mutation>& output)
{
    if (input.empty())
        return false;
    bool const receiptOnly = input.size() == 1 && input.front().Currency == 0 &&
        input.front().Debit == 0 && input.front().Credit == 0;
    for (auto const& change : input)
        if (IsCharacterSpecific(change.Currency) || (!receiptOnly && !change.Debit && !change.Credit) ||
            !output.emplace(change.Currency, change).second)
            return false;
    return true;
}

inline OperationResult PlanOperation(std::map<std::uint32_t, Balance> const& balances,
    std::vector<Mutation> const& request, std::vector<Mutation> const& committedReceipt, OperationPlan& output)
{
    std::map<std::uint32_t, Mutation> changes;
    if (!IndexMutations(request, changes))
        return OperationResult::InvalidRequest;
    if (!committedReceipt.empty())
    {
        std::map<std::uint32_t, Mutation> receipt;
        return IndexMutations(committedReceipt, receipt) && receipt == changes ?
            OperationResult::AlreadyCommitted : OperationResult::ReceiptConflict;
    }
    OperationPlan candidate;
    for (auto const& [currency, change] : changes)
    {
        auto const found = balances.find(currency);
        Balance const before = found == balances.end() ? Balance{0, 0} : found->second;
        if (before.Revision == MaximumBalance)
            return OperationResult::RevisionExhausted;
        Balance after{0, before.Revision + 1};
        auto const result = Apply(before.Value, change.Debit, change.Credit, after.Value);
        if (result == Result::InsufficientFunds)
            return OperationResult::InsufficientFunds;
        if (result == Result::Overflow)
            return OperationResult::Overflow;
        candidate.Rows.push_back({change, before, after});
    }
    output = std::move(candidate);
    return OperationResult::Ready;
}
}

#endif
