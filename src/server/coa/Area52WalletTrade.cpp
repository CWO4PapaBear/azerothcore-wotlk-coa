#include "Area52WalletPending.h"
#include "Item.h"
#include "TradeData.h"
#include "Area52WalletTrade.h"
#include "AscensionFreePick.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "World.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
CheckoutResult CheckTradeGold(Player& player, std::uint32_t amount)
{
    if (player.RequiresWalletRecovery())
        return CheckoutResult::Rejected;
    if (!amount || !AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return CheckoutResult::Legacy;
    if (amount > std::uint32_t(std::numeric_limits<std::int32_t>::max()))
        return CheckoutResult::Rejected;
    Checkout checkout;
    return PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), {{0, amount, 0}}, checkout);
}

CheckoutResult PrepareTradeWallet(Player& first, Player& second, std::uint32_t firstOffer,
    std::uint32_t secondOffer, bool applyHooks, TradeWalletPlan& output)
{
    if (first.RequiresWalletRecovery() || second.RequiresWalletRecovery())
        return CheckoutResult::Rejected;
    auto tokens = [](Player& player)
    {
        Amount count = 0;
        if (auto* trade = player.GetTradeData())
            for (std::uint8_t index = 0; index < TRADE_SLOT_TRADED_COUNT; ++index)
                if (auto* item = trade->GetItem(TradeSlots(index)))
                    if (item->GetEntry() == BazaarToken)
                        count += item->GetCount();
        return count;
    };
    bool const sameAccount = first.GetSession()->GetAccountId() == second.GetSession()->GetAccountId();
    Amount const firstTokens = sameAccount ? 0 : tokens(first);
    Amount const secondTokens = sameAccount ? 0 : tokens(second);
    auto incoming = [](Player& recipient, Player& source)
    {
        std::map<std::uint32_t, Amount> credits;
        if (auto* trade = source.GetTradeData())
            for (std::uint8_t index = 0; index < TRADE_SLOT_TRADED_COUNT; ++index)
                if (auto* item = trade->GetItem(TradeSlots(index)))
                    if (UsesSharedCurrency(recipient, item->GetEntry()))
                        credits[item->GetEntry()] += item->GetCount();
        return credits;
    };
    auto const firstCredits = incoming(first, second);
    auto const secondCredits = incoming(second, first);
    if (!firstOffer && !secondOffer && !firstTokens && !secondTokens && firstCredits.empty() && secondCredits.empty())
        return CheckoutResult::Legacy;
    if (firstOffer > std::uint32_t(std::numeric_limits<std::int32_t>::max()) ||
        secondOffer > std::uint32_t(std::numeric_limits<std::int32_t>::max()))
        return CheckoutResult::Rejected;
    TradeWalletPlan candidate;
    auto prepare = [&](Player& player, std::uint32_t offered, std::uint32_t received,
        Amount outgoing, std::map<std::uint32_t, Amount> const& credits, bool sharedOutgoing, bool& shared)
    {
        if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
            return CheckoutResult::Legacy;
        Checkout checkout;
        auto mutations = [&](std::uint32_t debit, std::uint32_t credit)
        {
            std::vector<Mutation> changes;
            if (debit || credit || credits.empty())
                changes.push_back({0, debit, credit});
            for (auto const& [currency, amount] : credits)
                changes.push_back({currency, 0, amount});
            return changes;
        };
        ReserveRequest const reserve{sameAccount ? ReserveIntent::ClaimEscrow : ReserveIntent::Transfer, 0, outgoing, 0};
        auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(),
            mutations(offered, received), checkout, reserve);
        if (result != CheckoutResult::Ready)
            return result;
        if (applyHooks)
        {
            std::int32_t debit = -std::int32_t(offered);
            std::int32_t credit = std::int32_t(received);
            if (offered)
                sScriptMgr->OnPlayerMoneyChanged(&player, debit);
            if (received)
                sScriptMgr->OnPlayerMoneyChanged(&player, credit);
            if (debit > 0 || credit < 0 || debit == std::numeric_limits<std::int32_t>::min() ||
                (!debit && !credit && !outgoing && credits.empty() && !sharedOutgoing))
                return CheckoutResult::Rejected;
            result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(),
                mutations(std::uint32_t(-debit), std::uint32_t(credit)), checkout, reserve);
            if (result != CheckoutResult::Ready)
                return result;
        }
        if (auto cap = sWorld->getIntConfig(CONFIG_TRIAL_MONEY_CAP))
            if (player.GetSession()->IsTrialAccount())
                for (auto const& row : checkout.Plan.Rows)
                    if (!row.Change.Currency && row.After.Value > cap)
                        return CheckoutResult::Rejected;
        shared = true;
        candidate.Checkouts.push_back(std::move(checkout));
        return CheckoutResult::Ready;
    };
    auto one = prepare(first, firstOffer, secondOffer, firstTokens, firstCredits, !secondCredits.empty(), candidate.FirstShared);
    if (one != CheckoutResult::Ready && one != CheckoutResult::Legacy)
        return one;
    auto two = prepare(second, secondOffer, firstOffer, secondTokens, secondCredits, !firstCredits.empty(), candidate.SecondShared);
    if (two != CheckoutResult::Ready && two != CheckoutResult::Legacy)
        return two;
    if (candidate.Checkouts.empty())
        return CheckoutResult::Legacy;
    if (candidate.Checkouts.size() == 2 && candidate.Checkouts[0].Account == candidate.Checkouts[1].Account)
    {
        std::map<std::uint32_t, Mutation> totals;
        for (auto const& checkout : candidate.Checkouts)
            for (auto const& row : checkout.Plan.Rows)
            {
                auto& total = totals[row.Change.Currency];
                total.Currency = row.Change.Currency;
                if (Apply(total.Debit, 0, row.Change.Debit, total.Debit) != Result::Success ||
                    Apply(total.Credit, 0, row.Change.Credit, total.Credit) != Result::Success)
                    return CheckoutResult::Rejected;
            }
        std::vector<Mutation> changes;
        for (auto const& [currency, change] : totals)
            if (change.Debit || change.Credit)
                changes.push_back(change);
        if (changes.empty())
            changes.push_back({0, 0, 0});
        Checkout combined;
        auto result = PrepareSettlement(realm.Id.Realm, candidate.Checkouts[0].Account,
            changes, combined, {ReserveIntent::ClaimEscrow, 0});
        if (result != CheckoutResult::Ready)
            return result;
        candidate.Checkouts = {std::move(combined)};
    }
    output = std::move(candidate);
    return CheckoutResult::Ready;
}
}
