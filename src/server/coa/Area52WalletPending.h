#ifndef AREA52_WALLET_PENDING_H
#define AREA52_WALLET_PENDING_H

#include "Area52WalletSettlement.h"
#include <future>
#include <memory>

class Player;

namespace Area52::Wallet
{
enum class QueueResult { Legacy, Queued, Rejected };

struct PendingState
{
    std::map<std::uint32_t, Mutation> Changes;
    std::uint32_t Holds = 0;
    std::optional<std::uint32_t> GoldEffectsProjection;
    Checkout Pending;
    Checkout InFlight;
    ReserveRequest Reserve;
    std::vector<ReserveStep> ReserveSteps;
    std::shared_future<bool> Completion;
    std::weak_ptr<Transaction<CharacterDatabaseConnection>> TransactionRef;
};

bool InitializePending(Player& player);
QueueResult QueueCurrency(Player& player, std::uint32_t currency, Amount debit, Amount credit);
QueueResult QueueCurrencies(Player& player, std::vector<Mutation> const& changes);
bool UsesSharedCurrency(Player const& player, std::uint32_t currency);
std::optional<Amount> ReadAvailableCurrency(Player& player, std::uint32_t currency);
QueueResult ModifyGold(Player& player, std::int32_t amount, bool sendError);
bool AppendPending(Player& player, CharacterDatabaseTransaction const& transaction, bool physicalPersisted = true);
bool ResolvePending(Player& player, bool wait);
bool FlushPending(Player& player);
bool HoldPending(Player& player);
void ReleasePending(Player& player);
bool IsPendingHeld(Player const& player);
bool RefreshGoldProjection(Player& player);
bool HasGold(Player const& player, Amount amount);
bool BeforeExternalSettlement(std::uint32_t account);
QueueResult QueuePhysicalReserve(Player& player, Amount debit, Amount credit, Amount boundCredit,
    ReserveIntent intent = ReserveIntent::Spend);
}

#endif
