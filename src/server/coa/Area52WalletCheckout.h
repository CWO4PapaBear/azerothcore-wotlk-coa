#ifndef AREA52_WALLET_CHECKOUT_H
#define AREA52_WALLET_CHECKOUT_H

#include "Area52WalletDatabase.h"
#include "Area52WalletReserveSequence.h"

namespace Area52::Wallet
{
enum class CheckoutResult { Legacy, Ready, Rejected, Unavailable };

struct Checkout
{
    std::uint32_t Realm = 0;
    std::uint32_t Account = 0;
    std::string Operation;
    OperationPlan Plan;
    BoundReservePlan Reserve;
    std::optional<ReserveSequencePlan> ReserveSequence;
};

CheckoutResult PrepareCheckout(std::uint32_t realm, std::uint32_t account, std::uint32_t currency,
    Amount cost, Checkout& output);
bool AppendCheckout(CharacterDatabaseTransaction const& transaction, Checkout const& checkout);
}

#endif
