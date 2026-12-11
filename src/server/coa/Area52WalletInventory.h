#ifndef AREA52_WALLET_INVENTORY_H
#define AREA52_WALLET_INVENTORY_H
#include "Area52WalletPending.h"
namespace Area52::Wallet
{
std::optional<std::uint32_t> SharedItemCount(Player const& player, std::uint32_t item);
QueueResult GrantItemCurrency(Player& player, std::uint32_t item, std::uint32_t count);
QueueResult ConsumeItemCurrency(Player& player, std::uint32_t item, std::uint32_t count);
}
#endif
