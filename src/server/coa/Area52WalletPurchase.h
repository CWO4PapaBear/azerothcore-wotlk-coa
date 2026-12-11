#ifndef AREA52_WALLET_PURCHASE_H
#define AREA52_WALLET_PURCHASE_H

#include "Area52WalletDatabase.h"
#include "Area52WalletBoundReserve.h"

namespace Area52::Wallet
{
enum class PurchaseResult
{
    Committed,
    AlreadyCommitted,
    Rejected,
    Unresolved
};

using AppendDelivery = std::function<bool(CharacterDatabaseTransaction const&)>;
using PurchaseCallback = std::function<void(PurchaseResult)>;

void Purchase(WorldSession& session, std::uint32_t realm, std::string operation,
    std::vector<Mutation> request, AppendDelivery delivery, PurchaseCallback callback, ReserveRequest reserve = {});
}

#endif
