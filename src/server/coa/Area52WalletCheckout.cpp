#include "Area52WalletCheckout.h"
#include "Area52WalletSettlement.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "CryptoRandom.h"
#include "DatabaseEnv.h"
#include "QueryResult.h"
#include <array>
#include <ctime>

namespace Area52::Wallet
{
CheckoutResult PrepareCheckout(std::uint32_t realm, std::uint32_t account, std::uint32_t currency,
    Amount cost, Checkout& output)
{
    if (!cost)
        return CheckoutResult::Rejected;
    return PrepareSettlement(realm, account, {{currency, cost, 0}}, output);
}

bool AppendCheckout(CharacterDatabaseTransaction const& transaction, Checkout const& checkout)
{
    if (!transaction || !transaction->IsValid())
        return false;
    if (AppendBoundReserve(transaction, checkout) && AppendOperation(transaction, checkout.Realm,
        checkout.Account, checkout.Operation, checkout.Plan, std::uint64_t(std::time(nullptr))))
        return true;
    transaction->Invalidate();
    return false;
}
}
