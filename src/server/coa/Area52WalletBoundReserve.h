#ifndef AREA52_WALLET_BOUND_RESERVE_H
#define AREA52_WALLET_BOUND_RESERVE_H

#include "Area52WalletAmount.h"
#include <vector>

namespace Area52::Wallet
{
inline constexpr std::uint32_t BazaarToken = 975001;
enum class ReserveIntent : std::uint8_t { Spend, Transfer, ClaimEscrow, Deletion };

struct ReserveRequest
{
    ReserveIntent Intent = ReserveIntent::Spend;
    Amount BoundCredit = 0;
    Amount PhysicalDebit = 0;
    Amount PhysicalCredit = 0;
};

struct BoundReservePlan
{
    bool Active = false;
    bool Enforced = true;
    Amount Before = 0;
    Amount Revision = 0;
    Amount Held = 0;
    Amount After = 0;
    Amount Consumed = 0;
    Amount BoundCredit = 0;
    ReserveIntent Intent = ReserveIntent::Spend;
    Amount WalletBefore = 0;
    Amount PhysicalDebit = 0;
    Amount PhysicalCredit = 0;
    bool operator==(BoundReservePlan const&) const = default;
};

inline bool PlanBoundReserve(Amount wallet, Amount escrow, Amount reserve, Amount revision,
    Amount debit, Amount credit, ReserveRequest request, bool enforced, BoundReservePlan& output)
{
    Amount held;
    Amount available;
    if (revision == MaximumBalance || Apply(wallet, 0, escrow, held) != Result::Success ||
        Apply(wallet, debit, credit, available) != Result::Success)
        return false;
    Amount totalDebit;
    Amount totalCredit;
    if (Apply(debit, 0, request.Intent == ReserveIntent::ClaimEscrow ? 0 : request.PhysicalDebit, totalDebit) != Result::Success ||
        Apply(credit, 0, request.PhysicalCredit, totalCredit) != Result::Success ||
        request.BoundCredit > totalCredit)
        return false;
    if (request.Intent != ReserveIntent::Spend && request.BoundCredit)
        return false;
    if (request.Intent == ReserveIntent::ClaimEscrow &&
        (debit || credit > escrow || (request.PhysicalDebit && request.PhysicalDebit != credit) || request.PhysicalCredit))
        return false;
    Amount ownedAfter;
    Amount const newCredit = request.Intent == ReserveIntent::ClaimEscrow ? 0 : totalCredit;
    if (Apply(held, totalDebit, newCredit, ownedAfter) != Result::Success)
        return false;
    Amount consumed = 0;
    Amount after = reserve;
    if (enforced || request.Intent == ReserveIntent::Deletion)
    {
        if (enforced && reserve > held)
            return false;
        if (request.Intent == ReserveIntent::Transfer && totalDebit > held - reserve)
            return false;
        if (request.Intent == ReserveIntent::Spend || request.Intent == ReserveIntent::Deletion)
            consumed = totalDebit < reserve ? totalDebit : reserve;
        if (Apply(reserve, consumed, request.BoundCredit, after) != Result::Success || (enforced && after > ownedAfter))
            return false;
    }
    output = {true, enforced, reserve, revision, held, after, consumed,
        enforced ? request.BoundCredit : 0, request.Intent, wallet,
        request.Intent == ReserveIntent::ClaimEscrow ? credit : request.PhysicalDebit, request.PhysicalCredit};
    return true;
}

inline bool AllocateBoundRefund(Amount consumed, std::uint32_t units, Amount pricePerUnit,
    std::vector<Amount>& output)
{
    if (!units || units > 255 || consumed / units > pricePerUnit ||
        (consumed / units == pricePerUnit && consumed % units))
        return false;
    std::vector<Amount> result(units, consumed / units);
    for (std::uint32_t index = 0; index < consumed % units; ++index)
        ++result[index];
    output = std::move(result);
    return true;
}
}

#endif
