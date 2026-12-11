#ifndef AREA52_WALLET_TRADE_H
#define AREA52_WALLET_TRADE_H

#include "Area52WalletSettlement.h"
class Player;

namespace Area52::Wallet
{
struct TradeWalletPlan
{
    bool FirstShared = false;
    bool SecondShared = false;
    std::vector<Checkout> Checkouts;
};
CheckoutResult CheckTradeGold(Player& player, std::uint32_t amount);
CheckoutResult PrepareTradeWallet(Player& first, Player& second, std::uint32_t firstOffer,
    std::uint32_t secondOffer, bool applyHooks, TradeWalletPlan& output);
}

#endif
