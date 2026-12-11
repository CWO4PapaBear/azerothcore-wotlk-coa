#ifndef AREA52_WALLET_MAIL_ITEM_H
#define AREA52_WALLET_MAIL_ITEM_H

class Player;
class Item;
struct Mail;

namespace Area52::Wallet
{
bool HandleWalletMailItem(Player& player, Mail& mail, Item& item);
}

#endif
