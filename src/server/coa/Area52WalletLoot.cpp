#include "Area52WalletLoot.h"
#include "Area52WalletPending.h"
#include "Area52WalletSnapshot.h"
#include "CoATestZoneBonus.h"
#include "DatabaseEnv.h"
#include "Group.h"
#include "LootItemStorage.h"
#include "LootMgr.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "World.h"
#include "WorldPacket.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
LootResult ClaimLootMoney(Player& player, Loot& loot, bool share)
{
    std::vector<Player*> recipients;
    bool const grouped = share && player.GetGroup();
    if (grouped)
    {
        for (GroupReference* member = player.GetGroup()->GetFirstMember(); member; member = member->next())
            if (auto* target = member->GetSource())
                if (player.IsAtLootRewardDistance(target) &&
                    sScriptMgr->OnAllowedToLootContainerCheck(target, player.GetLootGUID()))
                    recipients.push_back(target);
    }
    else
        recipients.push_back(&player);
    bool shared = UsesSharedCurrency(player, 0);
    for (auto* target : recipients)
        shared |= UsesSharedCurrency(*target, 0);
    if (!shared)
        return LootResult::Legacy;
    if (recipients.empty() || !loot.gold)
        return LootResult::Rejected;
    for (auto* target : recipients)
        if (target->IsBeingTeleportedFar() || !FlushPending(*target))
            return LootResult::Rejected;
    uint32 const sourceGold = loot.gold;
    sScriptMgr->OnPlayerBeforeLootMoney(&player, &loot);
    uint32 const dropped = loot.gold;
    if (!grouped)
        sScriptMgr->OnPlayerAfterCreatureLootMoney(&player);
    struct Award {Player* Target; uint32 Announced; int32 Applied; bool Shared;};
    std::vector<Award> awards;
    std::map<uint32, Amount> credits;
    auto reject = [&]() { loot.gold = sourceGold; return LootResult::Rejected; };
    uint32 const each = grouped ? dropped / recipients.size() : dropped;
    for (auto* target : recipients)
    {
        if (target->HasPlayerFlag(PLAYER_FLAGS_NO_PLAY_TIME))
            continue;
        uint32 amount = each;
        if (target->HasPlayerFlag(PLAYER_FLAGS_PARTIAL_PLAY_TIME))
        {
            amount /= 2;
            if (!amount)
                continue;
        }
        if (amount > uint32(std::numeric_limits<int32>::max()))
            return reject();
        int32 applied = int32(amount);
        sScriptMgr->OnPlayerMoneyChanged(target, applied);
        if (applied < 0)
            return reject();
        bool const wallet = UsesSharedCurrency(*target, 0);
        if (wallet)
        {
            auto& total = credits[target->GetSession()->GetAccountId()];
            if (Amount(applied) > MaximumBalance - total)
                return reject();
            total += applied;
        }
        else if (uint64(target->GetMoney()) + uint32(applied) > MAX_MONEY_AMOUNT)
            return reject();
        awards.push_back({target, amount, applied, wallet});
    }
    if (credits.empty())
    {
        Player* owner = UsesSharedCurrency(player, 0) ? &player : nullptr;
        for (auto* target : recipients)
            if (!owner && UsesSharedCurrency(*target, 0))
                owner = target;
        if (!owner)
            return reject();
        credits.emplace(owner->GetSession()->GetAccountId(), 0);
    }
    std::vector<Checkout> checkouts;
    for (auto const& [account, amount] : credits)
    {
        Checkout checkout;
        if (PrepareSettlement(realm.Id.Realm, account, {{0, 0, amount}}, checkout) != CheckoutResult::Ready)
            return reject();
        auto cap = sWorld->getIntConfig(CONFIG_TRIAL_MONEY_CAP);
        for (auto const& award : awards)
            if (award.Target->GetSession()->GetAccountId() == account && award.Target->GetSession()->IsTrialAccount()
                && cap && checkout.Plan.Rows.front().After.Value > cap)
                return reject();
        checkouts.push_back(std::move(checkout));
    }
    auto transaction = CharacterDatabase.BeginTransaction();
    for (auto const& award : awards)
    {
        if (!award.Target->AppendInventoryAndGoldSnapshot(transaction))
            return reject();
        if (!award.Shared && award.Applied)
        {
            transaction->Append("UPDATE characters SET money=money+{} WHERE guid={} AND money={}",
                award.Applied, award.Target->GetGUID().GetCounter(), award.Target->GetMoney());
            transaction->Append("INSERT INTO area52_account_wallet_source_guard(source_type,source_id,matched_rows) "
                "VALUES(4,{},ROW_COUNT())", award.Target->GetGUID().GetCounter());
            transaction->Append("DELETE FROM area52_account_wallet_source_guard WHERE source_type=4 AND source_id={}",
                award.Target->GetGUID().GetCounter());
        }
    }
    if (loot.containerGUID && !sLootItemStorage->AppendStoredLootRemoval(transaction, loot.containerGUID, 0, sourceGold, 0))
        return reject();
    if (!AppendSettlements(transaction, checkouts))
        return reject();
    auto outcome = CommitSettlements(transaction, checkouts);
    if (outcome != SettlementResult::Committed)
    {
        if (outcome == SettlementResult::Unresolved)
            for (auto* target : recipients)
            {
                target->RequireWalletRecovery();
                target->GetSession()->KickPlayer("Wallet loot money requires reload");
            }
        return reject();
    }
    loot.NotifyMoneyRemoved();
    for (auto const& award : awards)
    {
        if (award.Shared)
            NotifyWalletChanged(*award.Target->GetSession());
        else
            award.Target->SetMoney(award.Target->GetMoney() + uint32(award.Applied));
        award.Target->UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_LOOT_MONEY, award.Announced);
        WorldPacket packet(SMSG_LOOT_MONEY_NOTIFY, 5);
        packet << award.Announced << uint8(grouped && recipients.size() > 1 ? 0 : 1);
        award.Target->SendDirectMessage(&packet);
    }
    sScriptMgr->OnLootMoney(&player, dropped);
    loot.gold = 0;
    if (loot.containerGUID)
        sLootItemStorage->ForgetStoredLootRemoval(loot.containerGUID, 0, sourceGold, 0, loot);
    return LootResult::Committed;
}

LootResult ClaimLootCurrency(Player& player, Loot& loot, LootItem const& item, bool runeBonus)
{
    if (!UsesSharedCurrency(player, item.itemid))
        return LootResult::Legacy;
    if (!item.count || item.randomPropertyId || player.IsBeingTeleportedFar() || !FlushPending(player))
        return LootResult::Rejected;
    uint32 count = item.count;
    if (runeBonus && item.itemid == 375250)
        count = std::max(count, TestZoneBonus::Apply(&player, TestZoneBonus::Reward::Runes, count));
    if (QueueCurrency(player, item.itemid, 0, count) != QueueResult::Queued)
        return LootResult::Rejected;
    auto transaction = CharacterDatabase.BeginTransaction();
    if (loot.containerGUID && !sLootItemStorage->AppendStoredLootRemoval(transaction,
        loot.containerGUID, item.itemid, item.count, item.itemIndex))
    {
        player.RequireWalletRecovery();
        player.GetSession()->KickPlayer("Wallet loot source requires reload");
        return LootResult::Rejected;
    }
    player.SaveToDB(transaction, false, false);
    if (!AppendPending(player, transaction))
        return LootResult::Rejected;
    CharacterDatabase.AsyncCommitTransaction(transaction).m_future.get();
    if (!ResolvePending(player, true))
        return LootResult::Rejected;
    player.ItemAddedQuestCheck(item.itemid, count);
    player.UpdateAchievementCriteria(ACHIEVEMENT_CRITERIA_TYPE_OWN_ITEM, item.itemid, count);
    return LootResult::Committed;
}
}
