#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletRefund.h"
#include "Area52WalletVendor.h"
#include "Area52WalletSnapshot.h"
#include "AscensionFreePick.h"
#include "DatabaseEnv.h"
#include "DBCStores.h"
#include "Item.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "WorldPacket.h"
#include "WorldSession.h"
#include <limits>
#include <map>
#include <vector>

namespace Area52::Wallet
{
bool RefundVendorItem(Player& player, Item& item, ItemExtendedCostEntry const& cost)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return false;
    auto reject = [&]()
    {
        WorldPacket packet(SMSG_ITEM_REFUND_RESULT, 12);
        packet << item.GetGUID() << std::uint32_t(10);
        player.SendDirectMessage(&packet);
        return true;
    };
    if (player.RequiresWalletRecovery())
        return reject();
    std::map<std::uint32_t, Amount> credits;
    credits[0] = item.GetPaidMoney();
    credits[43308] = cost.reqhonorpoints;
    credits[43307] = cost.reqarenapoints;
    for (std::uint32_t index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
        if (cost.reqitem[index] && cost.reqitemcount[index] && SharedVendorCurrency(cost.reqitem[index]))
        {
            Amount amount;
            if (Apply(credits[cost.reqitem[index]], 0, cost.reqitemcount[index], amount) != Result::Success)
                return reject();
            credits[cost.reqitem[index]] = amount;
        }
    auto mutations = [&]()
    {
        std::vector<Mutation> result;
        for (auto const& [currency, amount] : credits)
            if (amount)
                result.push_back({currency, 0, amount});
        return result;
    };
    auto changes = mutations();
    if (changes.empty())
        return false;
    Amount boundCredit = 0;
    bool boundMetadata = false;
    if (credits[BazaarToken])
    {
        auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_REFUND);
        statement->SetData(0, item.GetGUID().GetCounter());
        statement->SetData(1, realm.Id.Realm);
        statement->SetData(2, player.GetSession()->GetAccountId());
        auto row = CharacterDatabase.Query(statement);
        if (!row)
            return reject();
        boundCredit = row->Fetch()[0].Get<Amount>();
        if (boundCredit > credits[BazaarToken])
            return reject();
        boundMetadata = true;
    }
    Checkout checkout;
    auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), changes, checkout, {ReserveIntent::Spend, boundCredit});
    if (result == CheckoutResult::Legacy)
        return false;
    if (result != CheckoutResult::Ready)
        return reject();
    if (credits[0])
    {
        if (credits[0] > Amount(std::numeric_limits<std::int32_t>::max()))
            return reject();
        auto money = std::int32_t(credits[0]);
        sScriptMgr->OnPlayerMoneyChanged(&player, money);
        if (money <= 0)
            return reject();
        credits[0] = std::uint32_t(money);
        if (PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), mutations(), checkout, {ReserveIntent::Spend, boundCredit}) != CheckoutResult::Ready)
            return reject();
    }
    for (std::uint32_t index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
        if (cost.reqitem[index] && cost.reqitemcount[index] && !SharedVendorCurrency(cost.reqitem[index]))
        {
            ItemPosCountVec destination;
            if (player.CanStoreNewItem(NULL_BAG, NULL_SLOT, destination, cost.reqitem[index], cost.reqitemcount[index]) != EQUIP_ERR_OK)
                return reject();
        }
    WorldPacket success(SMSG_ITEM_REFUND_RESULT, 64);
    success << item.GetGUID() << std::uint32_t(0) << item.GetPaidMoney()
        << cost.reqhonorpoints << cost.reqarenapoints;
    for (std::uint32_t index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
        success << cost.reqitem[index] << cost.reqitemcount[index];
    auto transaction = CharacterDatabase.BeginTransaction();
    if (boundMetadata)
    {
        auto* claim = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_BOUND_REFUND_REDEMPTION);
        claim->SetData(0, item.GetGUID().GetCounter());
        claim->SetData(1, checkout.Realm);
        claim->SetData(2, checkout.Account);
        claim->SetData(3, checkout.Operation);
        claim->SetData(4, item.GetGUID().GetCounter());
        claim->SetData(5, checkout.Realm);
        claim->SetData(6, checkout.Account);
        claim->SetData(7, boundCredit);
        transaction->Append(claim);
        auto* remove = CharacterDatabase.GetPreparedStatement(CHAR_DEL_A52_BOUND_REFUND);
        remove->SetData(0, item.GetGUID().GetCounter());
        remove->SetData(1, checkout.Realm);
        remove->SetData(2, checkout.Account);
        remove->SetData(3, boundCredit);
        transaction->Append(remove);
    }
    item.SetNotRefundable(&player, true, &transaction);
    auto bag = item.GetBagSlot();
    auto slot = item.GetSlot();
    player.DestroyItem(bag, slot, true);
    auto recover = [&]()
    {
        player.RequireWalletRecovery();
        player.GetSession()->KickPlayer("Wallet refund requires inventory reload");
        return true;
    };
    std::vector<std::pair<Item*, std::uint32_t>> deliveries;
    for (std::uint32_t index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
        if (cost.reqitem[index] && cost.reqitemcount[index] && !SharedVendorCurrency(cost.reqitem[index]))
        {
            ItemPosCountVec destination;
            if (player.CanStoreNewItem(NULL_BAG, NULL_SLOT, destination, cost.reqitem[index], cost.reqitemcount[index]) != EQUIP_ERR_OK)
                return recover();
            auto* reward = player.StoreNewItem(destination, cost.reqitem[index], true, 0, true);
            if (!reward)
                return recover();
            deliveries.emplace_back(reward, cost.reqitemcount[index]);
        }
    if (!player.AppendInventoryAndGoldSnapshot(transaction) || !AppendCheckout(transaction, checkout))
        return recover();
    if (CommitSettlement(transaction, checkout) != SettlementResult::Committed)
        return recover();
    NotifyWalletChanged(*player.GetSession());
    player.SendDirectMessage(&success);
    for (auto const& [reward, count] : deliveries)
        player.SendNewItem(reward, count, true, false, true);
    return true;
}
}
