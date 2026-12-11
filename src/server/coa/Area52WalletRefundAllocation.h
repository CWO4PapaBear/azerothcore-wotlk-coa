#ifndef AREA52_WALLET_REFUND_ALLOCATION_H
#define AREA52_WALLET_REFUND_ALLOCATION_H

#include "Area52WalletOperation.h"
#include <limits>
#include <vector>

namespace Area52::Wallet
{
inline bool AllocateRefundGold(OperationPlan const& payment, std::uint32_t units,
    std::vector<std::uint32_t>& output)
{
    if (!units || units > 255)
        return false;
    Amount gold = 0;
    for (auto const& row : payment.Rows)
        if (row.Change.Currency == 0)
        {
            if (row.Change.Credit || Apply(gold, 0, row.Change.Debit, gold) != Result::Success)
                return false;
        }
    Amount const perUnit = gold / units;
    Amount const remainder = gold % units;
    if (perUnit > std::numeric_limits<std::uint32_t>::max() ||
        (remainder && perUnit == std::numeric_limits<std::uint32_t>::max()))
        return false;
    std::vector<std::uint32_t> result(units, std::uint32_t(perUnit));
    for (std::uint32_t index = 0; index < remainder; ++index)
        ++result[index];
    output = std::move(result);
    return true;
}
}

#endif
