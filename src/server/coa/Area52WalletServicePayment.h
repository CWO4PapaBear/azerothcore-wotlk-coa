#ifndef AREA52_WALLET_SERVICE_PAYMENT_H
#define AREA52_WALLET_SERVICE_PAYMENT_H

#include "Area52WalletPending.h"
#include "Player.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
inline void AbortServicePayment(Player& player)
{
    if (!player.GetAccountWalletState() || player.RequiresWalletRecovery())
        return;
    player.RequireWalletRecovery();
    player.GetSession()->KickPlayer("Wallet service transaction requires authoritative reload");
}

inline bool PrepareServicePayment(Player& player, std::uint32_t cost)
{
    if (cost > std::uint32_t(std::numeric_limits<std::int32_t>::max()) ||
        !player.HasEnoughMoney(cost) || !player.ModifyMoney(-std::int32_t(cost)))
        return false;
    if (player.GetAccountWalletState() && QueueCurrency(player, 0, 0, 0) != QueueResult::Queued)
    {
        AbortServicePayment(player);
        return false;
    }
    return true;
}

inline bool CommitServicePayment(Player& player)
{
    if (!player.GetAccountWalletState())
        return true;
    if (!FlushPending(player))
    {
        AbortServicePayment(player);
        return false;
    }
    return true;
}
}

#endif
