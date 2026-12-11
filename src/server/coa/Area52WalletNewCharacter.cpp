#include "Area52WalletRuntime.h"
#include "Area52WalletNewCharacter.h"
#include "Area52WalletCurrencyCatalog.h"
#include "AscensionFreePick.h"
#include "Bag.h"
#include "Config.h"
#include "Player.h"
#include "Realm.h"
#include "WorldSession.h"
#include <map>
#include <vector>

namespace Area52::Wallet
{
CheckoutResult PrepareNewCharacter(Player& player, Checkout& checkout)
{
    if (!AscensionFreePick::Applies(&player) || player.GetSession()->IsBot())
        return CheckoutResult::Legacy;
    if (!RuntimeReady())
        return CheckoutResult::Rejected;
    if (!RuntimeEnabled())
        return CheckoutResult::Legacy;
    if (!CurrencyCatalogReady() || player.IsInWorld() || player.RequiresWalletRecovery())
        return CheckoutResult::Rejected;
    std::map<std::uint32_t, Amount> credits;
    credits[0] = player.GetMoney();
    credits[43308] = player.GetHonorPoints();
    credits[43307] = player.GetArenaPoints();
    std::vector<std::uint16_t> consumed;
    auto collect = [&](std::uint8_t bag, std::uint8_t slot)
    {
        auto* item = player.GetItemByPos(bag, slot);
        if (!item || !IsSharedItemCurrency(item->GetEntry()))
            return true;
        if (item->IsBag())
            return false;
        Amount after;
        if (Apply(credits[item->GetEntry()], 0, item->GetCount(), after) != Result::Success)
            return false;
        credits[item->GetEntry()] = after;
        consumed.push_back((std::uint16_t(bag) << 8) | slot);
        return true;
    };
    for (std::uint16_t slot = 0; slot < PLAYER_SLOT_END; ++slot)
    {
        if (!collect(INVENTORY_SLOT_BAG_0, std::uint8_t(slot)))
            return CheckoutResult::Rejected;
        auto* item = player.GetItemByPos(INVENTORY_SLOT_BAG_0, std::uint8_t(slot));
        if (item && item->IsBag())
        {
            auto* bag = static_cast<Bag*>(item);
            for (std::uint8_t inner = 0; inner < bag->GetBagSize(); ++inner)
                if (!collect(std::uint8_t(slot), inner))
                    return CheckoutResult::Rejected;
        }
    }
    std::vector<Mutation> changes;
    for (auto const& [currency, amount] : credits)
        if (amount)
            changes.push_back({currency, 0, amount});
    if (changes.empty())
        changes.push_back({0, 0, 0});
    auto result = PrepareSettlement(realm.Id.Realm, player.GetSession()->GetAccountId(), changes, checkout);
    if (result != CheckoutResult::Ready)
        return result;
    for (auto position : consumed)
        player.DestroyItem(std::uint8_t(position >> 8), std::uint8_t(position), false);
    player.SetMoney(0);
    player.SetHonorPoints(0);
    player.SetArenaPoints(0);
    return CheckoutResult::Ready;
}
}
