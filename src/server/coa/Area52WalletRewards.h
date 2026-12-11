#ifndef AREA52_WALLET_REWARDS_H
#define AREA52_WALLET_REWARDS_H

#include "Area52WalletOperation.h"

namespace Area52::Wallet
{
template<class Reward, class IsShared>
bool SplitRewardCurrencies(std::vector<Reward> const& rewards, Amount copper, IsShared isShared,
    std::vector<Reward>& items, std::vector<Mutation>& credits)
{
    std::vector<Reward> retained;
    std::map<std::uint32_t, Amount> amounts;
    if (copper)
        amounts.emplace(0, copper);
    for (auto const& reward : rewards)
    {
        if (!reward.itemId || !reward.count)
            return false;
        if (!IsCharacterSpecific(reward.itemId) && isShared(reward.itemId))
        {
            if (reward.randomPropertyId)
                return false;
            auto& amount = amounts[reward.itemId];
            Amount result;
            if (Apply(amount, 0, reward.count, result) != Result::Success)
                return false;
            amount = result;
        }
        else
            retained.push_back(reward);
    }
    std::vector<Mutation> planned;
    for (auto const& [currency, amount] : amounts)
        planned.push_back({currency, 0, amount});
    items = std::move(retained);
    credits = std::move(planned);
    return true;
}
}

#endif
