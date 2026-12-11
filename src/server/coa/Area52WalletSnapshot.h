#ifndef AREA52_WALLET_SNAPSHOT_H
#define AREA52_WALLET_SNAPSHOT_H

#include "Area52WalletDatabase.h"

class Player;

namespace Area52::Wallet
{
bool CanPublishSnapshot(Player const& player);
void PublishWalletUnavailable(WorldSession& session);
void PublishSnapshot(WorldSession& session, std::uint32_t realm, std::string token);
void NotifyWalletChanged(WorldSession& session);

inline bool ValidSnapshotToken(std::string_view token)
{
    return !token.empty() && token.size() <= 20 &&
        token.find_first_not_of("0123456789") == std::string_view::npos;
}

inline bool SnapshotMessages(std::string const& token, BalanceSnapshot const& balances,
    std::map<std::uint32_t, Amount> const& characterBalances, std::vector<std::string>& output)
{
    if (!ValidSnapshotToken(token) || balances.size() + characterBalances.size() > 4096)
        return false;
    for (auto const& [currency, balance] : balances)
        if (IsCharacterSpecific(currency))
            return false;
    for (auto const& [currency, amount] : characterBalances)
        if (!IsCharacterSpecific(currency))
            return false;
    std::vector<std::string> messages{"BEGIN|" + token + "|1"};
    for (auto const& [currency, balance] : balances)
        messages.push_back("ROW|" + token + "|" + std::to_string(currency) + "|" + Format(balance.Value) + "|A");
    for (auto const& [currency, amount] : characterBalances)
        messages.push_back("ROW|" + token + "|" + std::to_string(currency) + "|" + Format(amount) + "|C");
    messages.push_back("END|" + token + "|" + std::to_string(balances.size() + characterBalances.size()));
    output = std::move(messages);
    return true;
}
}

#endif
