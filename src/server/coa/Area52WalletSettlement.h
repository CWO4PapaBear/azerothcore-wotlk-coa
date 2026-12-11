#ifndef AREA52_WALLET_SETTLEMENT_H
#define AREA52_WALLET_SETTLEMENT_H

#include "Area52WalletCheckout.h"

namespace Area52::Wallet
{
enum class SettlementResult { Committed, Rejected, Unresolved };

CheckoutResult PrepareSettlement(std::uint32_t realm, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, ReserveRequest request = {});
CheckoutResult PrepareOrderedSettlement(std::uint32_t realm, std::uint32_t account,
    std::vector<Mutation> const& changes, Checkout& output, std::vector<ReserveStep> const& steps);
SettlementResult ResolveSettlement(Checkout const& checkout, bool acknowledged);
SettlementResult CommitSettlement(CharacterDatabaseTransaction const& transaction, Checkout const& checkout);
bool AppendSettlements(CharacterDatabaseTransaction const& transaction, std::vector<Checkout> const& checkouts);
SettlementResult CommitSettlements(CharacterDatabaseTransaction const& transaction,
    std::vector<Checkout> const& checkouts);
}

#endif
