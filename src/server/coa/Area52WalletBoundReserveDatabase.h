#ifndef AREA52_WALLET_BOUND_RESERVE_DATABASE_H
#define AREA52_WALLET_BOUND_RESERVE_DATABASE_H

#include "Area52WalletReserveSequence.h"
#include "Area52WalletOperation.h"
#include "DatabaseEnvFwd.h"
#include <string>

namespace Area52::Wallet
{
struct Checkout;
enum class CheckoutResult;
CheckoutResult PrepareDeletedCharacterReserve(std::uint32_t realm, std::uint32_t account,
    std::uint32_t character, Checkout& checkout);
bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction const& transaction, Checkout const& checkout);
bool PrepareBoundReserve(Checkout& checkout, ReserveRequest request);
bool PrepareBoundReserveSequence(Checkout& checkout, std::vector<ReserveStep> const& steps);
bool AppendBoundReserve(CharacterDatabaseTransaction const& transaction, Checkout const& checkout);
bool MatchBoundReserveReceipt(Checkout const& checkout);
bool MatchBoundReserveReplay(std::uint32_t realm, std::uint32_t account, std::string const& operation,
    std::vector<Mutation> const& changes, ReserveRequest request);
bool AppendBoundRefund(CharacterDatabaseTransaction const& transaction, std::uint32_t item,
    Checkout const& checkout, Amount share);
}

#endif
