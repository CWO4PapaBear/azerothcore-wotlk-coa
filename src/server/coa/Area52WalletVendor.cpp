#include "Area52WalletCurrencyCatalog.h"
#include "Area52WalletVendor.h"
#include "AscensionFreePick.h"
#include "DBCStores.h"
#include "DatabaseEnv.h"
#include "Item.h"
#include "ObjectMgr.h"
#include "Player.h"
#include "Realm.h"
#include "ScriptMgr.h"
#include "WorldSession.h"
#include <limits>

namespace Area52::Wallet
{
bool SharedVendorCurrency(std::uint32_t currency)
{
    if (IsCharacterSpecific(currency))
        return false;
    if (!currency || currency == 43308 || currency == 43307 || currency == 97751 || currency == 1297306)
        return true;
    return IsSharedItemCurrency(currency);
}

CheckoutResult CheckVendorCurrency(Player& player, std::uint32_t currency, Amount cost)
{
    if (!cost || !SharedVendorCurrency(currency) || !AscensionFreePick::Applies(&player) ||
        player.GetSession()->IsBot())
        return CheckoutResult::Legacy;
    if (player.RequiresWalletRecovery())
        return CheckoutResult::Rejected;
    Checkout checkout;
    return PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), {{currency, cost, 0}}, checkout);
}

CheckoutResult PrepareVendorPayment(Player& player, std::uint32_t gold, std::uint32_t extendedCost,
    std::uint32_t count, Checkout& output)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return CheckoutResult::Legacy;
    if (!count || player.RequiresWalletRecovery() || gold > std::uint32_t(std::numeric_limits<std::int32_t>::max()))
        return CheckoutResult::Rejected;
    std::map<std::uint32_t, Amount> costs;
    auto add = [&](std::uint32_t currency, std::uint32_t price)
    {
        Amount amount = Amount(price) * count;
        if (amount > std::numeric_limits<std::uint32_t>::max())
            return false;
        if (amount && SharedVendorCurrency(currency))
        {
            Amount total;
            if (Apply(costs[currency], 0, amount, total) != Result::Success)
                return false;
            costs[currency] = total;
        }
        return true;
    };
    if (gold)
        costs[0] = gold;
    if (extendedCost)
    {
        auto const* cost = sItemExtendedCostStore.LookupEntry(extendedCost);
        if (!cost || !add(43308, cost->reqhonorpoints) || !add(43307, cost->reqarenapoints))
            return CheckoutResult::Rejected;
        for (std::uint32_t index = 0; index < MAX_ITEM_EXTENDED_COST_REQUIREMENTS; ++index)
            if (cost->reqitem[index] && !add(cost->reqitem[index], cost->reqitemcount[index]))
                return CheckoutResult::Rejected;
    }
    if (costs.empty())
        return CheckoutResult::Legacy;
    auto mutations = [&]()
    {
        std::vector<Mutation> result;
        for (auto const& [currency, amount] : costs)
            if (amount)
                result.push_back({currency, amount, 0});
        return result;
    };
    auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), mutations(), output);
    if (result != CheckoutResult::Ready || !gold)
        return result;
    std::int32_t debit = -std::int32_t(gold);
    sScriptMgr->OnPlayerMoneyChanged(&player, debit);
    if (debit >= 0 || debit == std::numeric_limits<std::int32_t>::min())
        return CheckoutResult::Rejected;
    costs[0] = std::uint32_t(-debit);
    return PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), mutations(), output);
}

void AppendVendorRefund(CharacterDatabaseTransaction const& transaction, Item& item)
{
    auto* statement = CharacterDatabase.GetPreparedStatement(CHAR_DEL_ITEM_REFUND_INSTANCE);
    statement->SetData(0, item.GetGUID().GetCounter());
    transaction->Append(statement);
    statement = CharacterDatabase.GetPreparedStatement(CHAR_INS_ITEM_REFUND_INSTANCE);
    statement->SetData(0, item.GetGUID().GetCounter());
    statement->SetData(1, item.GetRefundRecipient());
    statement->SetData(2, item.GetPaidMoney());
    statement->SetData(3, std::uint16_t(item.GetPaidExtendedCost()));
    transaction->Append(statement);
}
}
