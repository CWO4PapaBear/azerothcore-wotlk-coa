#ifndef AREA52_WALLET_MIGRATION_H
#define AREA52_WALLET_MIGRATION_H

#include <cstdint>
#include <functional>

class WorldSession;

namespace Area52::Wallet
{
using MigrationCallback = std::function<void(bool)>;
void PrepareFirstLogin(WorldSession& session, std::uint32_t realm, MigrationCallback callback);
}

#endif
