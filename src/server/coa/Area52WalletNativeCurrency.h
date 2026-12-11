#ifndef AREA52_WALLET_NATIVE_CURRENCY_H
#define AREA52_WALLET_NATIVE_CURRENCY_H

#include "Area52WalletPending.h"
#include "ObjectGuid.h"
#include <functional>

namespace Area52::Wallet
{
QueueResult ModifyNativeCurrency(Player& player, std::uint32_t currency, std::int32_t amount,
    CharacterDatabaseTransaction const& transaction);
QueueResult SetNativeCurrency(Player& player, std::uint32_t currency, Amount amount);
QueueResult ResetAllNativeCurrency(std::uint32_t currency);
bool RefreshNativeCurrencies(Player& player);
QueueResult AwardWeeklyArenaPoints(std::map<ObjectGuid, std::uint32_t> const& awards,
    std::function<bool(CharacterDatabaseTransaction const&)> const& appendSource);
}

#endif
