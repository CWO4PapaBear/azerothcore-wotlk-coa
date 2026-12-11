#ifndef AREA52_WALLET_AUCTION_H
#define AREA52_WALLET_AUCTION_H

#include "Area52WalletSettlement.h"
#include "Mail.h"
#include <functional>
#include <memory>

class AuctionHouseObject;
struct AuctionEntry;

namespace Area52::Wallet
{
class AuctionDelivery
{
public:
    void Stage(CharacterDatabaseTransaction const& transaction, MailDraft draft, MailReceiver const& receiver,
        MailSender const& sender, MailCheckMask checked, std::uint32_t delay);
    void AfterCommit(std::function<void()> action) { _actions.push_back(std::move(action)); }
    void Fail() { _valid = false; }
    bool Valid() const { return _valid; }
    void Publish();
private:
    struct Delivery { MailDraft Draft; StagedMail Mail; };
    std::vector<Delivery> _mail;
    std::vector<std::function<void()>> _actions;
    bool _valid = true;
};

void SendAuctionDraft(CharacterDatabaseTransaction const& transaction, MailDraft draft,
    MailReceiver const& receiver, MailSender const& sender, MailCheckMask checked, std::uint32_t delay,
    AuctionDelivery* delivery);
void AuctionAfterCommit(AuctionDelivery* delivery, std::function<void()> action);
std::uint32_t AuctionOwnerAccount(ObjectGuid guid);
bool AuctionQuarantined(std::uint32_t id);
bool HandleWalletAuctionSell(Player& player, AuctionHouseObject& house, AuctionEntry& auction,
    Item* const* items, std::uint32_t const* counts, std::uint32_t size, std::uint32_t total);
bool HandleWalletAuctionBid(Player& player, AuctionHouseObject& house, AuctionEntry& auction, std::uint32_t price);
bool HandleWalletAuctionCancel(Player& player, AuctionHouseObject& house, AuctionEntry& auction);
bool HandleWalletAuctionExpiry(AuctionHouseObject& house, AuctionEntry& auction);
}

#endif
