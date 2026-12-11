#include "Area52WalletAuction.h"
#include "Area52WalletSnapshot.h"
#include "AscensionFreePick.h"
#include "AuctionHouseMgr.h"
#include "AuctionHouseSearcher.h"
#include "CharacterCache.h"
#include "GameTime.h"
#include "Item.h"
#include "Log.h"
#include "ObjectAccessor.h"
#include "Player.h"
#include "RBAC.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "World.h"
#include "WorldSession.h"
#include <cmath>
#include <limits>
#include <set>

namespace Area52::Wallet
{
namespace
{
std::set<std::uint32_t> Quarantined;

bool Applies(Player& player)
{
    return AscensionFreePick::Applies(&player) && !player.GetSession()->IsBot();
}

bool SafeAuctionAmounts(AuctionEntry const& auction)
{
    if (!auction.auctionHouseEntry || auction.bid > MAX_MONEY_AMOUNT || auction.buyout > MAX_MONEY_AMOUNT)
        return false;
    float const calculated = CalculatePct(auction.bid, auction.auctionHouseEntry->cutPercent) *
        sWorld->getRate(RATE_AUCTION_CUT);
    if (!std::isfinite(calculated) || calculated < 0 ||
        double(calculated) > std::numeric_limits<std::int32_t>::max())
        return false;
    auto const cut = std::uint32_t(calculated);
    auto const gross = std::uint64_t(auction.bid) + auction.deposit;
    return gross >= cut && gross - cut <= std::numeric_limits<std::uint32_t>::max();
}

bool Reject(Player& player, std::uint32_t id, AuctionAction action,
    AuctionError error = ERR_AUCTION_DATABASE_ERROR)
{
    player.GetSession()->SendAuctionCommandResult(id, action, error);
    return true;
}

CheckoutResult PrepareDebit(Player& player, std::uint32_t debit, Checkout& checkout,
    ReserveRequest const& reserve = {})
{
    if (player.RequiresWalletRecovery() || debit > std::uint32_t(std::numeric_limits<std::int32_t>::max()))
        return CheckoutResult::Rejected;
    auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(),
        {{0, debit, 0}}, checkout, reserve);
    if (result != CheckoutResult::Ready || !debit)
        return result;
    std::int32_t hooked = -std::int32_t(debit);
    sScriptMgr->OnPlayerMoneyChanged(&player, hooked);
    if (hooked > 0 || hooked == std::numeric_limits<std::int32_t>::min())
        return CheckoutResult::Rejected;
    return PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(),
        {{0, std::uint32_t(-hooked), 0}}, checkout, reserve);
}

void BeginGuard(CharacterDatabaseTransaction const& transaction)
{
    transaction->Append("DROP TEMPORARY TABLE IF EXISTS area52_wallet_auction_guard");
    transaction->Append("CREATE TEMPORARY TABLE area52_wallet_auction_guard "
        "(ok TINYINT NOT NULL CHECK (ok=1)) ENGINE=InnoDB");
}

void OneRow(CharacterDatabaseTransaction const& transaction)
{
    transaction->Append("INSERT INTO area52_wallet_auction_guard VALUES(IF(ROW_COUNT()=1,1,0))");
}

void GuardAuction(CharacterDatabaseTransaction const& transaction, AuctionEntry const& auction)
{
    BeginGuard(transaction);
    transaction->Append("INSERT INTO area52_wallet_auction_guard SELECT IF(houseid={} AND itemguid={} "
        "AND itemowner={} AND buyoutprice={} AND time={} AND buyguid={} AND lastbid={} "
        "AND startbid={} AND deposit={},1,0) FROM auctionhouse WHERE id={} FOR UPDATE",
        std::uint32_t(auction.houseId), auction.item_guid.GetCounter(), auction.owner.GetCounter(),
        auction.buyout, std::uint32_t(auction.expire_time), auction.bidder.GetCounter(), auction.bid,
        auction.startbid, auction.deposit, auction.Id);
    OneRow(transaction);
    transaction->Append("INSERT INTO area52_wallet_auction_guard SELECT IF(itemEntry={} AND count={} "
        "AND owner_guid={},1,0) FROM item_instance WHERE guid={} FOR UPDATE",
        auction.item_template, auction.itemCount, auction.owner.GetCounter(), auction.item_guid.GetCounter());
    OneRow(transaction);
}

SettlementResult Commit(Player& player, AuctionEntry const& auction, CharacterDatabaseTransaction const& transaction,
    Checkout const& checkout)
{
    if (!AppendCheckout(transaction, checkout))
        return SettlementResult::Rejected;
    transaction->Append("DROP TEMPORARY TABLE area52_wallet_auction_guard");
    auto result = CommitSettlement(transaction, checkout);
    if (result == SettlementResult::Unresolved)
    {
        Quarantined.insert(auction.Id);
        player.RequireWalletRecovery();
        player.GetSession()->KickPlayer("Auction wallet transaction requires receipt recovery");
        LOG_ERROR("auctionHouse", "Auction {} quarantined for wallet operation {}", auction.Id, checkout.Operation);
    }
    if (result == SettlementResult::Committed)
        NotifyWalletChanged(*player.GetSession());
    return result;
}

void LogAction(Player& player, AuctionEntry const& auction, char const* action)
{
    auto* session = player.GetSession();
    LOG_INFO("entities.player.auctionhouse",
        "AuctionHouse wallet: Account {} (IP {}), Player {} (GUID {}) {} auction {}, item {} x{}, bid {}, buyout {}, deposit {}",
        session->GetAccountId(), session->GetRemoteAddress(), player.GetName(), player.GetGUID().GetCounter(),
        action, auction.Id, auction.item_template, auction.itemCount, auction.bid, auction.buyout, auction.deposit);
    if (session->HasPermission(rbac::RBAC_PERM_LOG_GM_TRADE))
        LOG_GM(session->GetAccountId(), "GM {} (Account {}) {} auction {}, item {} x{}, bid {}, buyout {}",
            player.GetName(), session->GetAccountId(), action, auction.Id, auction.item_template,
            auction.itemCount, auction.bid, auction.buyout);
}
}

void AuctionDelivery::Stage(CharacterDatabaseTransaction const& transaction, MailDraft draft,
    MailReceiver const& receiver, MailSender const& sender, MailCheckMask checked, std::uint32_t delay)
{
    auto staged = draft.StagePlayerMailTo(transaction, receiver, sender, checked, delay);
    if (!staged)
    {
        Fail();
        return;
    }
    _mail.push_back({std::move(draft), *staged});
}

void AuctionDelivery::Publish()
{
    for (auto& delivery : _mail)
        delivery.Draft.PublishStagedMail(delivery.Mail,
            ObjectAccessor::FindPlayerByLowGUID(delivery.Mail.receiverGuidLow));
    _mail.clear();
    for (auto& action : _actions)
        action();
    _actions.clear();
}

void SendAuctionDraft(CharacterDatabaseTransaction const& transaction, MailDraft draft,
    MailReceiver const& receiver, MailSender const& sender, MailCheckMask checked, std::uint32_t delay,
    AuctionDelivery* delivery)
{
    if (delivery)
        delivery->Stage(transaction, std::move(draft), receiver, sender, checked, delay);
    else
        draft.SendMailTo(transaction, receiver, sender, checked, delay);
}

void AuctionAfterCommit(AuctionDelivery* delivery, std::function<void()> action)
{
    if (delivery)
        delivery->AfterCommit(std::move(action));
    else
        action();
}

std::uint32_t AuctionOwnerAccount(ObjectGuid guid)
{
    if (auto* player = ObjectAccessor::FindConnectedPlayer(guid))
        return player->GetSession()->GetAccountId();
    auto result = CharacterDatabase.Query("SELECT COALESCE(NULLIF(account,0),deleteInfos_Account,0) "
        "FROM characters WHERE guid={}", guid.GetCounter());
    return result ? result->Fetch()[0].Get<std::uint32_t>() : 0;
}

bool AuctionQuarantined(std::uint32_t id)
{
    return Quarantined.count(id) != 0;
}

bool HandleWalletAuctionSell(Player& player, AuctionHouseObject& house, AuctionEntry& input,
    Item* const* items, std::uint32_t const* counts, std::uint32_t size, std::uint32_t total)
{
    if (!Applies(player))
        return false;
    if (!size || size > MAX_AUCTION_ITEMS || !total)
        return Reject(player, 0, AUCTION_SELL_ITEM);
    Checkout checkout;
    ReserveRequest reserve;
    if (items[0]->GetEntry() == BazaarToken)
        reserve = {ReserveIntent::Transfer, 0, total, 0};
    auto prepared = PrepareDebit(player, input.deposit, checkout, reserve);
    if (prepared == CheckoutResult::Legacy)
        return false;
    if (prepared != CheckoutResult::Ready)
        return Reject(player, 0, AUCTION_SELL_ITEM, ERR_AUCTION_NOT_ENOUGHT_MONEY);
    bool const whole = size == 1 && counts[0] == items[0]->GetCount();
    std::unique_ptr<Item> clone;
    if (!whole)
        clone.reset(items[0]->CloneItem(total, &player));
    Item* escrow = whole ? items[0] : clone.get();
    if (!escrow)
        return Reject(player, 0, AUCTION_SELL_ITEM);
    auto auction = std::make_unique<AuctionEntry>(input);
    auction->item_guid = escrow->GetGUID();
    auction->item_template = escrow->GetEntry();
    auction->itemCount = total;
    auto transaction = CharacterDatabase.BeginTransaction();
    if (!player.AppendInventoryAndGoldSnapshot(transaction))
        return Reject(player, 0, AUCTION_SELL_ITEM);
    BeginGuard(transaction);
    for (std::uint32_t i = 0; i < size; ++i)
    {
        auto* item = items[i];
        transaction->Append("INSERT INTO area52_wallet_auction_guard SELECT IF(owner_guid={} "
            "AND itemEntry={} AND count={},1,0) FROM item_instance WHERE guid={} FOR UPDATE",
            player.GetGUID().GetCounter(), item->GetEntry(), item->GetCount(), item->GetGUID().GetCounter());
        OneRow(transaction);
        transaction->Append("INSERT INTO area52_wallet_auction_guard SELECT IF(guid={},1,0) "
            "FROM character_inventory WHERE item={} FOR UPDATE",
            player.GetGUID().GetCounter(), item->GetGUID().GetCounter());
        OneRow(transaction);
        if (counts[i] == item->GetCount())
        {
            item->DeleteFromInventoryDB(transaction);
            if (!whole)
                item->DeleteFromDB(transaction);
        }
        else
            transaction->Append("UPDATE item_instance SET count=count-{} WHERE guid={}",
                counts[i], item->GetGUID().GetCounter());
    }
    if (clone)
        clone->SaveToDB(transaction);
    auction->SaveToDB(transaction);
    if (Commit(player, *auction, transaction, checkout) != SettlementResult::Committed)
        return Reject(player, 0, AUCTION_SELL_ITEM);
    for (std::uint32_t i = 0; i < size; ++i)
    {
        auto* item = items[i];
        if (counts[i] == item->GetCount())
        {
            player.MoveItemFromInventory(item->GetBagSlot(), item->GetSlot(), true);
            item->SetState(ITEM_UNCHANGED, &player);
            if (!whole)
                delete item;
        }
        else
        {
            item->SetCount(item->GetCount() - counts[i]);
            item->SetState(ITEM_CHANGED, &player);
            player.ItemRemovedQuestCheck(item->GetEntry(), counts[i]);
            item->SendUpdateToPlayer(&player);
        }
    }
    if (clone)
        clone.release();
    sAuctionMgr->AddAItem(escrow);
    house.AddAuction(auction.get());
    player.GetSession()->SendAuctionCommandResult(auction->Id, AUCTION_SELL_ITEM, ERR_AUCTION_OK);
    player.UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_CREATE_AUCTION, 1);
    LogAction(player, *auction, "created");
    auction.release();
    return true;
}

bool HandleWalletAuctionBid(Player& player, AuctionHouseObject& house, AuctionEntry& auction, std::uint32_t price)
{
    if (!Applies(player))
        return false;
    auto const owner = AuctionOwnerAccount(auction.owner);
    if (!owner || owner == player.GetSession()->GetAccountId() || player.RequiresWalletRecovery() ||
        AuctionQuarantined(auction.Id) || !SafeAuctionAmounts(auction) ||
        auction.expire_time <= GameTime::GetGameTime().count())
        return Reject(player, auction.Id, AUCTION_PLACE_BID);
    if (price > MAX_MONEY_AMOUNT || price <= auction.bid || price < auction.startbid)
        return Reject(player, auction.Id, AUCTION_PLACE_BID, ERR_AUCTION_HIGHER_BID);
    bool const buyout = auction.buyout && price >= auction.buyout;
    auto const amount = buyout ? auction.buyout : price;
    if (!buyout && std::uint64_t(price) < std::uint64_t(auction.bid) + auction.GetAuctionOutBid())
        return Reject(player, auction.Id, AUCTION_PLACE_BID, ERR_AUCTION_BID_INCREMENT);
    if (amount < auction.bid)
        return Reject(player, auction.Id, AUCTION_PLACE_BID);
    auto const debit = auction.bidder == player.GetGUID() ? amount - auction.bid : amount;
    Checkout checkout;
    auto prepared = PrepareDebit(player, debit, checkout);
    if (prepared == CheckoutResult::Legacy)
        return false;
    if (prepared != CheckoutResult::Ready)
        return Reject(player, auction.Id, AUCTION_PLACE_BID, ERR_AUCTION_NOT_ENOUGHT_MONEY);
    if (auction.bidder && auction.bidder != player.GetGUID() && !AuctionOwnerAccount(auction.bidder))
        return Reject(player, auction.Id, AUCTION_PLACE_BID);
    auto transaction = CharacterDatabase.BeginTransaction();
    GuardAuction(transaction, auction);
    AuctionDelivery delivery;
    if (auction.bidder && auction.bidder != player.GetGUID())
        sAuctionMgr->SendAuctionOutbiddedMail(&auction, amount, &player, transaction, true, true, &delivery);
    AuctionEntry next = auction;
    next.bidder = player.GetGUID();
    next.bid = amount;
    if (!SafeAuctionAmounts(next))
        return Reject(player, auction.Id, AUCTION_PLACE_BID);
    if (buyout)
    {
        sAuctionMgr->SendAuctionSalePendingMail(&next, transaction, true, &delivery);
        sAuctionMgr->SendAuctionSuccessfulMail(&next, transaction, true, true, true, &delivery);
        sAuctionMgr->SendAuctionWonMail(&next, transaction, true, true, true, &delivery);
        next.DeleteFromDB(transaction);
    }
    else
    {
        auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_UPD_AUCTION_BID);
        statement->SetData(0, next.bidder.GetCounter());
        statement->SetData(1, next.bid);
        statement->SetData(2, next.Id);
        transaction->Append(statement);
    }
    if (!delivery.Valid() || Commit(player, auction, transaction, checkout) != SettlementResult::Committed)
        return Reject(player, auction.Id, AUCTION_PLACE_BID);
    auction.bidder = next.bidder;
    auction.bid = next.bid;
    if (buyout)
        sAuctionMgr->RemoveAItem(auction.item_guid);
    else
        sAuctionMgr->GetAuctionHouseSearcher()->UpdateBid(&auction);
    delivery.Publish();
    player.UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_HIGHEST_AUCTION_BID, amount);
    player.GetSession()->SendAuctionCommandResult(auction.Id, AUCTION_PLACE_BID, ERR_AUCTION_OK, 0);
    LogAction(player, auction, buyout ? "bought" : "bid on");
    if (buyout)
    {
        sScriptMgr->OnAuctionSuccessful(&house, &auction);
        house.RemoveAuction(&auction);
    }
    return true;
}

bool HandleWalletAuctionCancel(Player& player, AuctionHouseObject& house, AuctionEntry& auction)
{
    if (!Applies(player))
        return false;
    if (auction.owner != player.GetGUID() || AuctionQuarantined(auction.Id) || player.RequiresWalletRecovery())
        return Reject(player, auction.Id, AUCTION_CANCEL);
    Item* item = sAuctionMgr->GetAItem(auction.item_guid);
    if (!item || !SafeAuctionAmounts(auction) || (auction.bidder && !AuctionOwnerAccount(auction.bidder)))
        return Reject(player, auction.Id, AUCTION_CANCEL);
    Checkout checkout;
    auto prepared = PrepareDebit(player, auction.bidder ? auction.GetAuctionCut() : 0, checkout);
    if (prepared == CheckoutResult::Legacy)
        return false;
    if (prepared != CheckoutResult::Ready)
        return Reject(player, auction.Id, AUCTION_CANCEL, ERR_AUCTION_NOT_ENOUGHT_MONEY);
    auto transaction = CharacterDatabase.BeginTransaction();
    GuardAuction(transaction, auction);
    AuctionDelivery delivery;
    if (auction.bidder)
        sAuctionMgr->SendAuctionCancelledToBidderMail(&auction, transaction, true, &delivery);
    delivery.Stage(transaction, MailDraft(auction.BuildAuctionMailSubject(AUCTION_CANCELED),
        AuctionEntry::BuildAuctionMailBody(ObjectGuid::Empty, 0, auction.buyout, auction.deposit)).AddItem(item),
        MailReceiver(&player), MailSender(&auction), MAIL_CHECK_MASK_COPIED, 0);
    auction.DeleteFromDB(transaction);
    if (!delivery.Valid() || Commit(player, auction, transaction, checkout) != SettlementResult::Committed)
        return Reject(player, auction.Id, AUCTION_CANCEL);
    sAuctionMgr->RemoveAItem(auction.item_guid);
    delivery.Publish();
    player.GetSession()->SendAuctionCommandResult(auction.Id, AUCTION_CANCEL, ERR_AUCTION_OK);
    LogAction(player, auction, "cancelled");
    house.RemoveAuction(&auction);
    return true;
}

bool HandleWalletAuctionExpiry(AuctionHouseObject& house, AuctionEntry& auction)
{
    if (!AscensionFreePick::Enabled())
        return false;
    auto const account = AuctionOwnerAccount(auction.owner);
    if (!account)
    {
        Quarantined.insert(auction.Id);
        LOG_ERROR("auctionHouse", "Expired auction {} quarantined: owner account unresolved", auction.Id);
        return true;
    }
    Checkout checkout;
    auto const prepared = PrepareSettlement(realm.Id.Realm, account, {{0, 0, 0}}, checkout);
    if (prepared == CheckoutResult::Legacy)
        return false;
    if (prepared != CheckoutResult::Ready || AuctionQuarantined(auction.Id) || !SafeAuctionAmounts(auction) ||
        (auction.bidder && !AuctionOwnerAccount(auction.bidder)))
        return true;
    auto transaction = CharacterDatabase.BeginTransaction();
    GuardAuction(transaction, auction);
    AuctionDelivery delivery;
    if (auction.bidder)
    {
        sAuctionMgr->SendAuctionSuccessfulMail(&auction, transaction, true, true, true, &delivery);
        sAuctionMgr->SendAuctionWonMail(&auction, transaction, true, true, true, &delivery);
    }
    else
        sAuctionMgr->SendAuctionExpiredMail(&auction, transaction, true, true, &delivery);
    if (!delivery.Valid() || !AppendCheckout(transaction, checkout))
        return true;
    auction.DeleteFromDB(transaction);
    transaction->Append("DROP TEMPORARY TABLE area52_wallet_auction_guard");
    auto const result = CommitSettlement(transaction, checkout);
    if (result == SettlementResult::Unresolved)
    {
        Quarantined.insert(auction.Id);
        LOG_ERROR("auctionHouse", "Expired auction {} quarantined for wallet operation {}",
            auction.Id, checkout.Operation);
    }
    if (result != SettlementResult::Committed)
        return true;
    sAuctionMgr->RemoveAItem(auction.item_guid);
    delivery.Publish();
    if (auction.bidder)
        sScriptMgr->OnAuctionSuccessful(&house, &auction);
    else
        sScriptMgr->OnAuctionExpire(&house, &auction);
    house.RemoveAuction(&auction);
    return true;
}
}
