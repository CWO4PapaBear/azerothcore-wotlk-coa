#include "Area52WalletInventory.h"
#include "Player.h"
#include "WorldSession.h"
#include <algorithm>
#include <limits>

namespace Area52::Wallet
{
namespace
{
QueueResult Recover(Player& player)
{
    player.RequireWalletRecovery();
    player.GetSession()->KickPlayer("Wallet item operation requires authoritative reload");
    return QueueResult::Rejected;
}
}

std::optional<std::uint32_t> SharedItemCount(Player const& player, std::uint32_t item)
{
    if (!item || !UsesSharedCurrency(player, item))
        return {};
    auto& mutablePlayer = const_cast<Player&>(player);
    auto balance = ReadAvailableCurrency(mutablePlayer, item);
    if (!balance)
    {
        Recover(mutablePlayer);
        return 0;
    }
    return std::uint32_t(std::min<Amount>(*balance, std::numeric_limits<std::uint32_t>::max()));
}

QueueResult GrantItemCurrency(Player& player, std::uint32_t item, std::uint32_t count)
{
    if (!item || !UsesSharedCurrency(player, item))
        return QueueResult::Legacy;
    if (!count)
        return QueueResult::Rejected;
    if (QueueCurrency(player, item, 0, count) != QueueResult::Queued)
        return Recover(player);
    player.AddKnownCurrency(item);
    player.ItemAddedQuestCheck(item, count);
    player.UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_OWN_ITEM, item, count);
    return QueueResult::Queued;
}

QueueResult ConsumeItemCurrency(Player& player, std::uint32_t item, std::uint32_t count)
{
    if (!item || !UsesSharedCurrency(player, item))
        return QueueResult::Legacy;
    if (!count)
        return QueueResult::Queued;
    if (QueueCurrency(player, item, count, 0) != QueueResult::Queued)
        return Recover(player);
    player.ItemRemovedQuestCheck(item, count);
    return QueueResult::Queued;
}
}
