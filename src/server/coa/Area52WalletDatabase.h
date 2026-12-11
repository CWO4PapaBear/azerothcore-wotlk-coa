#ifndef AREA52_WALLET_DATABASE_H
#define AREA52_WALLET_DATABASE_H

#include "Area52WalletOperation.h"
#include "DatabaseEnvFwd.h"
#include <functional>
#include <optional>

class WorldSession;

namespace Area52::Wallet
{
using BalanceSnapshot = std::map<std::uint32_t, Balance>;
using LoadCallback = std::function<void(std::optional<BalanceSnapshot>)>;
using ReceiptCallback = std::function<void(std::optional<std::vector<Mutation>>)>;

bool ValidOperationId(std::string_view operation);
void LoadBalances(WorldSession& session, std::uint32_t realm, LoadCallback callback);
void LoadReceipt(WorldSession& session, std::uint32_t realm, std::string const& operation,
    ReceiptCallback callback);
bool AppendOperation(CharacterDatabaseTransaction const& transaction, std::uint32_t realm,
    std::uint32_t account, std::string const& operation, OperationPlan const& plan, std::uint64_t timestamp);
}

#endif
