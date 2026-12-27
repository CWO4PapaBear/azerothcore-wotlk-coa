#ifndef AREA52_WALLET_BAZAAR_DEPOSIT_H
#define AREA52_WALLET_BAZAAR_DEPOSIT_H
class Player;
class Item;
namespace Area52::Wallet
{
bool DepositBazaarTokens(Player& player, Item& item);
}
#endif
