#ifndef AREA52_WALLET_REFUND_H
#define AREA52_WALLET_REFUND_H
class Player;
class Item;
struct ItemExtendedCostEntry;
namespace Area52::Wallet
{
bool RefundVendorItem(Player& player, Item& item, ItemExtendedCostEntry const& cost);
}
#endif
