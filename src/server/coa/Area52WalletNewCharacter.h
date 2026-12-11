#ifndef AREA52_WALLET_NEW_CHARACTER_H
#define AREA52_WALLET_NEW_CHARACTER_H

#include "Area52WalletSettlement.h"
class Player;

namespace Area52::Wallet
{
CheckoutResult PrepareNewCharacter(Player& player, Checkout& checkout);
}

#endif
