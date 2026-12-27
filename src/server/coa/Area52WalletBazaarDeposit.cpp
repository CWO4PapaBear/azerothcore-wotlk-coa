#include "Area52WalletBazaarDeposit.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "Area52WalletPending.h"
#include "Area52WalletSnapshot.h"
#include "AscensionFreePick.h"
#include "Chat.h"
#include "Item.h"
#include "Player.h"
#include "Realm.h"
#include "WorldSession.h"

namespace Area52::Wallet
{
bool DepositBazaarTokens(Player& player, Item& item)
{
    if (item.GetEntry() != BazaarToken || !AscensionFreePick::Applies(&player))
        return false;
    auto reject = [&]()
    {
        ChatHandler(player.GetSession()).SendSysMessage("Bazaar Token deposit could not be completed. Your tokens were kept.");
        return true;
    };
    auto recover = [&]()
    {
        player.RequireWalletRecovery();
        player.GetSession()->KickPlayer("Bazaar Token deposit requires authoritative reload");
        return true;
    };
    if (!player.GetAccountWalletState() || player.RequiresWalletRecovery() || player.IsBeingTeleportedFar() ||
        player.GetSession()->IsBot() || item.GetOwnerGUID() != player.GetGUID() || item.IsInTrade() ||
        item.IsWrapped() || !item.GetCount() || item.GetItemRandomPropertyId() ||
        player.GetUseableItemByPos(item.GetBagSlot(), item.GetSlot()) != &item || !FlushPending(player))
        return reject();
    auto saved = CharacterDatabase.BeginTransaction();
    if (!player.AppendInventoryAndGoldSnapshot(saved) ||
        !CharacterDatabase.AsyncCommitTransaction(saved).m_future.get() || !ResolvePending(player, true))
        return recover();
    uint32 const count = item.GetCount();
    uint32 const guid = item.GetGUID().GetCounter();
    uint32 const owner = player.GetGUID().GetCounter();
    Checkout checkout;
    if (PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), {{BazaarToken, 0, count}},
        checkout, {ReserveIntent::ClaimEscrow, 0, count, 0}) != CheckoutResult::Ready)
        return reject();
    auto transaction = CharacterDatabase.BeginTransaction();
    transaction->Append("DROP TEMPORARY TABLE IF EXISTS area52_wallet_bazaar_deposit_guard");
    transaction->Append("CREATE TEMPORARY TABLE area52_wallet_bazaar_deposit_guard "
        "(ok TINYINT NOT NULL CHECK (ok=1)) ENGINE=InnoDB");
    transaction->Append("INSERT INTO area52_wallet_bazaar_deposit_guard SELECT IF(ii.count={},1,0) "
        "FROM item_instance ii JOIN character_inventory ci ON ci.item=ii.guid "
        "WHERE ii.guid={} AND ii.owner_guid={} AND ii.itemEntry={} AND ci.guid={} FOR UPDATE",
        count, guid, owner, BazaarToken, owner);
    transaction->Append("INSERT INTO area52_wallet_bazaar_deposit_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    transaction->Append("DELETE FROM character_inventory WHERE item={} AND guid={}", guid, owner);
    transaction->Append("INSERT INTO area52_wallet_bazaar_deposit_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    transaction->Append("DELETE FROM item_instance WHERE guid={} AND owner_guid={} AND itemEntry={} AND count={}",
        guid, owner, BazaarToken, count);
    transaction->Append("INSERT INTO area52_wallet_bazaar_deposit_guard VALUES(IF(ROW_COUNT()=1,1,0))");
    if (!AppendCheckout(transaction, checkout) || !AppendPhysicalOwnershipGuard(transaction, checkout))
        return reject();
    transaction->Append("DROP TEMPORARY TABLE area52_wallet_bazaar_deposit_guard");
    auto result = CommitSettlement(transaction, checkout);
    if (result == SettlementResult::Unresolved)
        return recover();
    if (result != SettlementResult::Committed)
        return reject();
    player.MoveItemFromInventory(item.GetBagSlot(), item.GetSlot(), true);
    delete &item;
    NotifyWalletChanged(*player.GetSession());
    ChatHandler(player.GetSession()).PSendSysMessage("Added {} Bazaar Tokens to your account wallet.", count);
    return true;
}
}
