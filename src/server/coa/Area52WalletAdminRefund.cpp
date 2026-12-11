#include "Area52WalletAdminRefund.h"
#include "Area52WalletPending.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletSnapshot.h"
#include "DatabaseEnv.h"
#include "DBCStores.h"
#include "Item.h"
#include "Mail.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "Realm.h"
#include "WorldSession.h"
#include <algorithm>
#include <memory>

namespace Area52::Wallet
{
AdminRefundResult RefundAdministrativeItem(Player* player, ObjectGuid owner, std::uint32_t entry,
    ItemExtendedCostEntry const& cost)
{
    auto ownership = CharacterDatabase.Query("SELECT account FROM characters WHERE guid={}", owner.GetCounter());
    if (!ownership)
        return AdminRefundResult::Rejected;
    auto const account = ownership->Fetch()[0].Get<uint32>();
    if (player && (player->GetGUID() != owner || player->GetSession()->GetAccountId() != account ||
        player->IsBeingTeleportedFar() || !FlushPending(*player)))
        return AdminRefundResult::Rejected;
    Checkout probe;
    auto enabled = PrepareSettlement(realm.Id.Realm, account, {{0, 0, 0}}, probe);
    if (enabled == CheckoutResult::Legacy)
        return AdminRefundResult::Legacy;
    if (enabled != CheckoutResult::Ready)
        return AdminRefundResult::Rejected;
    Item* source = player ? player->GetItemByEntry(entry) : nullptr;
    uint32 itemGuid = source ? source->GetGUID().GetCounter() : 0;
    uint32 held = source ? source->GetCount() : 0;
    if (!source)
    {
        auto item = CharacterDatabase.Query("SELECT ci.item,ii.count FROM character_inventory ci "
            "JOIN item_instance ii ON ii.guid=ci.item WHERE ci.guid={} AND ii.owner_guid={} AND ii.itemEntry={} "
            "ORDER BY ci.item LIMIT 1", owner.GetCounter(), owner.GetCounter(), entry);
        if (!item)
            return AdminRefundResult::Rejected;
        itemGuid = item->Fetch()[0].Get<uint32>();
        held = item->Fetch()[1].Get<uint32>();
        if (player)
            source = player->GetItemByGuid(ObjectGuid::Create<HighGuid::Item>(itemGuid));
    }
    if (!held || (player && (!source || source->IsInTrade() || source->GetCount() != held)))
        return AdminRefundResult::Rejected;
    std::map<uint32, Amount> credits;
    credits[ITEM_HONOR_POINTS_ID] = cost.reqhonorpoints;
    credits[ITEM_ARENA_POINTS_ID] = cost.reqarenapoints;
    std::vector<std::pair<uint32, uint32>> physical;
    for (uint32 index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
    {
        uint32 item = cost.reqitem[index];
        uint32 count = cost.reqitemcount[index];
        if (!item || !count)
            continue;
        if (!sObjectMgr->GetItemTemplate(item))
            return AdminRefundResult::Rejected;
        if (IsSharedItemCurrency(item))
        {
            if (count > MaximumBalance - credits[item])
                return AdminRefundResult::Rejected;
            credits[item] += count;
        }
        else
            physical.emplace_back(item, count);
    }
    Amount bound = 0;
    bool boundMetadata = credits[BazaarToken] != 0;
    if (boundMetadata)
    {
        auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_SEL_A52_BOUND_REFUND);
        statement->SetData(0, itemGuid);
        statement->SetData(1, realm.Id.Realm);
        statement->SetData(2, account);
        auto row = CharacterDatabase.Query(statement);
        if (!row || held != 1)
            return AdminRefundResult::MissingBoundMetadata;
        bound = row->Fetch()[0].Get<Amount>();
        if (bound > credits[BazaarToken])
            return AdminRefundResult::MissingBoundMetadata;
    }
    std::vector<Mutation> changes;
    for (auto const& [currency, amount] : credits)
        if (amount)
            changes.push_back({currency, 0, amount});
    if (changes.empty())
        changes.push_back({0, 0, 0});
    Checkout checkout;
    if (PrepareSettlement(realm.Id.Realm, account, changes, checkout, {ReserveIntent::Spend, bound})
        != CheckoutResult::Ready)
        return AdminRefundResult::Rejected;
    auto transaction = CharacterDatabase.BeginTransaction();
    if (boundMetadata)
    {
        auto* claim = CharacterDatabase.GetPreparedStatement(CHAR_INS_A52_BOUND_REFUND_REDEMPTION);
        claim->SetData(0, itemGuid);
        claim->SetData(1, checkout.Realm);
        claim->SetData(2, checkout.Account);
        claim->SetData(3, checkout.Operation);
        claim->SetData(4, itemGuid);
        claim->SetData(5, checkout.Realm);
        claim->SetData(6, checkout.Account);
        claim->SetData(7, bound);
        transaction->Append(claim);
        auto* remove = CharacterDatabase.GetPreparedStatement(CHAR_DEL_A52_BOUND_REFUND);
        remove->SetData(0, itemGuid);
        remove->SetData(1, checkout.Realm);
        remove->SetData(2, checkout.Account);
        remove->SetData(3, bound);
        transaction->Append(remove);
    }
    auto recover = [&]()
    {
        if (player)
        {
            player->RequireWalletRecovery();
            player->GetSession()->KickPlayer("Administrative wallet refund requires reload");
        }
        return AdminRefundResult::Rejected;
    };
    std::vector<std::pair<Item*, uint32>> delivered;
    std::vector<std::pair<std::unique_ptr<MailDraft>, StagedMail>> mails;
    struct Cleanup
    {
        decltype(mails)& Drafts;
        ~Cleanup() { for (auto& row : Drafts) row.first->DiscardItems(); }
    } cleanup{mails};
    if (player)
    {
        uint32 removed = 1;
        player->DestroyItemCount(source, removed, true);
        for (auto const& [item, count] : physical)
        {
            ItemPosCountVec destination;
            if (player->CanStoreNewItem(NULL_BAG, NULL_SLOT, destination, item, count) != EQUIP_ERR_OK)
                return recover();
            Item* stored = player->StoreNewItem(destination, item, true, 0, true);
            if (!stored)
                return recover();
            delivered.emplace_back(stored, count);
        }
        if (!player->AppendInventoryAndGoldSnapshot(transaction))
            return recover();
    }
    else
    {
        if (held > 1)
            transaction->Append("UPDATE item_instance ii JOIN character_inventory ci ON ci.item=ii.guid "
                "SET ii.count=ii.count-1 WHERE ii.guid={} AND ii.owner_guid={} AND ii.itemEntry={} AND ii.count={} "
                "AND ci.guid={}", itemGuid, owner.GetCounter(), entry, held, owner.GetCounter());
        else
            transaction->Append("DELETE ci FROM character_inventory ci JOIN item_instance ii ON ii.guid=ci.item "
                "WHERE ci.item={} AND ci.guid={} AND ii.owner_guid={} AND ii.itemEntry={} AND ii.count=1",
                itemGuid, owner.GetCounter(), owner.GetCounter(), entry);
        transaction->Append("INSERT INTO area52_account_wallet_source_guard(source_type,source_id,matched_rows) "
            "VALUES(5,{},ROW_COUNT())", itemGuid);
        transaction->Append("DELETE FROM area52_account_wallet_source_guard WHERE source_type=5 AND source_id={}", itemGuid);
        if (held == 1)
            Item::DeleteFromDB(transaction, itemGuid);
        for (auto const& [item, count] : physical)
        {
            uint32 remaining = count;
            while (remaining)
            {
                auto draft = std::make_unique<MailDraft>("Item Refund", "Your item has been removed and its currency restored.");
                for (uint32 slot = 0; slot < MAX_MAIL_ITEMS && remaining; ++slot)
                {
                    uint32 portion = std::min(remaining, uint32(std::max<int32>(1,
                        sObjectMgr->GetItemTemplate(item)->GetMaxStackSize())));
                    Item* reward = Item::CreateItem(item, portion);
                    if (!reward)
                    {
                        draft->DiscardItems();
                        return recover();
                    }
                    reward->SaveToDB(transaction);
                    draft->AddItem(reward);
                    remaining -= portion;
                }
                auto mail = draft->StagePlayerMailTo(transaction, MailReceiver(nullptr, owner.GetCounter()),
                    MailSender(MAIL_NORMAL, owner.GetCounter(), MAIL_STATIONERY_GM), MAIL_CHECK_MASK_NONE, 0);
                if (!mail)
                {
                    draft->DiscardItems();
                    return recover();
                }
                mails.emplace_back(std::move(draft), *mail);
            }
        }
    }
    if (!AppendCheckout(transaction, checkout) || CommitSettlement(transaction, checkout) != SettlementResult::Committed)
        return recover();
    for (auto& mail : mails)
        mail.first->PublishStagedMail(mail.second, nullptr);
    if (player)
    {
        NotifyWalletChanged(*player->GetSession());
        for (auto const& [item, count] : delivered)
            player->SendNewItem(item, count, true, false);
    }
    return AdminRefundResult::Committed;
}
}
