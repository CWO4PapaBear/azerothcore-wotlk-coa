#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletMailItem.h"
#include "Area52WalletSettlement.h"
#include "Area52WalletSnapshot.h"
#include "AscensionFreePick.h"
#include "CharacterCache.h"
#include "DatabaseEnv.h"
#include "Item.h"
#include "Mail.h"
#include "ObjectAccessor.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
bool HandleWalletMailItem(Player& player, Mail& mail, Item& item)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return false;
    auto const entry = item.GetEntry();
    bool const currency = IsSharedItemCurrency(entry);
    if (!mail.COD && !currency)
        return false;
    auto reject = [&](MailResponseResult error)
    {
        player.SendMailResult(mail.messageID, MAIL_ITEM_TAKEN, error);
        return true;
    };
    if (player.RequiresWalletRecovery() || mail.receiver != player.GetGUID().GetCounter() ||
        !item.GetCount() || mail.COD > std::uint32_t(std::numeric_limits<std::int32_t>::max()) ||
        (currency && item.GetItemRandomPropertyId()))
        return reject(MAIL_ERR_INTERNAL_ERROR);
    std::vector<Mutation> changes;
    if (mail.COD)
        changes.push_back({0, mail.COD, 0});
    if (currency)
        changes.push_back({entry, 0, item.GetCount()});
    Checkout checkout;
    auto prepared = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), changes, checkout, {ReserveIntent::ClaimEscrow, 0});
    if (prepared == CheckoutResult::Legacy)
        return false;
    if (prepared != CheckoutResult::Ready)
        return reject(MAIL_ERR_INTERNAL_ERROR);
    if (mail.COD)
    {
        std::int32_t debit = -std::int32_t(mail.COD);
        sScriptMgr->OnPlayerMoneyChanged(&player, debit);
        if (debit >= 0 || debit == std::numeric_limits<std::int32_t>::min())
            return reject(MAIL_ERR_INTERNAL_ERROR);
        changes.front().Debit = std::uint32_t(-debit);
        if (PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), changes, checkout, {ReserveIntent::ClaimEscrow, 0})
            != CheckoutResult::Ready)
            return reject(MAIL_ERR_NOT_ENOUGH_MONEY);
    }
    ItemPosCountVec destination;
    if (!currency)
    {
        auto error = player.CanStoreItem(NULL_BAG, NULL_SLOT, destination, &item, false);
        if (error != EQUIP_ERR_OK)
        {
            player.SendMailResult(mail.messageID, MAIL_ITEM_TAKEN, MAIL_ERR_EQUIP_ERROR, error);
            return true;
        }
    }
    auto transaction = CharacterDatabase.BeginTransaction();
    MailDraft payment(mail.subject, "");
    Optional<StagedMail> staged;
    Player* sender = nullptr;
    if (mail.COD)
    {
        sender = ObjectAccessor::FindPlayerByLowGUID(mail.sender);
        auto account = sender ? sender->GetSession()->GetAccountId() :
            sCharacterCache->GetCharacterAccountIdByGuid(ObjectGuid(HighGuid::Player, mail.sender));
        if (sender || account)
        {
            payment.AddMoney(mail.COD);
            staged = payment.StagePlayerMailTo(transaction, MailReceiver(sender, mail.sender),
                MailSender(MAIL_NORMAL, mail.receiver), MAIL_CHECK_MASK_COD_PAYMENT, 0);
            if (!staged)
                return reject(MAIL_ERR_INTERNAL_ERROR);
        }
    }
    transaction->Append("DROP TEMPORARY TABLE IF EXISTS area52_wallet_attachment_guard");
    transaction->Append("CREATE TEMPORARY TABLE area52_wallet_attachment_guard "
        "(ok TINYINT NOT NULL CHECK (ok=1)) ENGINE=InnoDB");
    transaction->Append("INSERT INTO area52_wallet_attachment_guard SELECT IF(cod={} "
        "AND deliver_time<=UNIX_TIMESTAMP() AND expire_time>UNIX_TIMESTAMP(),1,0) "
        "FROM mail WHERE id={} AND receiver={} FOR UPDATE", mail.COD, mail.messageID, mail.receiver);
    transaction->Append("INSERT INTO area52_wallet_attachment_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    transaction->Append("DELETE FROM mail_items WHERE mail_id={} AND item_guid={} AND receiver={}",
        mail.messageID, item.GetGUID().GetCounter(), mail.receiver);
    transaction->Append("INSERT INTO area52_wallet_attachment_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    transaction->Append("UPDATE mail SET cod=0,has_items=EXISTS(SELECT 1 FROM mail_items WHERE mail_id={}) "
        "WHERE id={} AND receiver={}", mail.messageID, mail.messageID, mail.receiver);
    auto const count = item.GetCount();
    auto const guid = item.GetGUID().GetCounter();
    if (currency)
    {
        transaction->Append("DELETE FROM item_instance WHERE guid={} AND itemEntry={} AND count={}",
            guid, entry, count);
        transaction->Append("INSERT INTO area52_wallet_attachment_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    }
    if (!AppendCheckout(transaction, checkout))
        return reject(MAIL_ERR_INTERNAL_ERROR);
    transaction->Append("DROP TEMPORARY TABLE area52_wallet_attachment_guard");
    if (!currency)
    {
        player.RemoveMItem(guid);
        item.SetState(ITEM_UNCHANGED);
        player.MoveItemToInventory(destination, &item, true);
        if (!player.AppendInventoryAndGoldSnapshot(transaction))
        {
            player.RequireWalletRecovery();
            player.GetSession()->KickPlayer("Wallet attachment inventory requires reload");
            return true;
        }
    }
    auto const result = AppendPhysicalOwnershipGuard(transaction, checkout) ?
        CommitSettlement(transaction, checkout) : SettlementResult::Rejected;
    if (result != SettlementResult::Committed)
    {
        if (!currency || result == SettlementResult::Unresolved)
        {
            player.RequireWalletRecovery();
            player.GetSession()->KickPlayer("Wallet attachment requires database readback");
        }
        return reject(MAIL_ERR_INTERNAL_ERROR);
    }
    mail.RemoveItem(guid);
    mail.COD = 0;
    mail.state = MAIL_STATE_CHANGED;
    player.m_mailsUpdated = true;
    if (currency)
    {
        player.RemoveMItem(guid);
        delete &item;
    }
    if (staged)
        payment.PublishStagedMail(*staged, sender);
    NotifyWalletChanged(*player.GetSession());
    player.SendMailResult(mail.messageID, MAIL_ITEM_TAKEN, MAIL_OK, 0, guid, count);
    sScriptMgr->OnPlayerTakeMailItem(&player, &mail, entry);
    return true;
}
}
