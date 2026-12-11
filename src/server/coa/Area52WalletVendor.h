#ifndef AREA52_WALLET_VENDOR_H
#define AREA52_WALLET_VENDOR_H

#include "Area52WalletSettlement.h"
class Player;
class Item;

namespace Area52::Wallet
{
bool SharedVendorCurrency(std::uint32_t currency);
CheckoutResult CheckVendorCurrency(Player& player, std::uint32_t currency, Amount cost);
CheckoutResult PrepareVendorPayment(Player& player, std::uint32_t gold, std::uint32_t extendedCost,
    std::uint32_t count, Checkout& output);
void AppendVendorRefund(CharacterDatabaseTransaction const& transaction, Item& item);
}

#endif
