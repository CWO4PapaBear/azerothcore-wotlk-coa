#ifndef AREA52_WALLET_LOOT_H
#define AREA52_WALLET_LOOT_H

class Player;
class Loot;
struct LootItem;

namespace Area52::Wallet
{
enum class LootResult { Legacy, Committed, Rejected };
LootResult ClaimLootMoney(Player& player, Loot& loot, bool share);
LootResult ClaimLootCurrency(Player& player, Loot& loot, LootItem const& item, bool runeBonus);
}

#endif
