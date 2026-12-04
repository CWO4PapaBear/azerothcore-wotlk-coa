#include "Area52FeaturedSetVariants.h"
#include "Area52FeaturedFlyingMounts.h"
#include "AscensionCollectibleSpellData.h"
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <string>

constexpr unsigned INVTYPE_2HWEAPON = 17, INVTYPE_SHIELD = 14;
enum TestSpellEffect { SPELL_EFFECT_LEARN_SPELL, SPELL_EFFECT_TRIGGER_SPELL };
enum TestAura { SPELL_AURA_MOUNTED, SPELL_AURA_MOD_INCREASE_MOUNTED_FLIGHT_SPEED };
struct Effect { unsigned ApplyAuraName = 999, Effect = 999, TriggerSpell = 0; };
struct Spell { std::array<Effect, 3> Effects{}; };
struct ItemSpell { unsigned SpellId = 0; };
struct Item { unsigned InventoryType = 0; std::array<ItemSpell, 5> Spells{}; };
struct ObjectManager
{
    std::map<unsigned, Item> Items;
    Item const* GetItemTemplate(unsigned id) const
    {
        auto const found = Items.find(id);
        return found == Items.end() ? nullptr : &found->second;
    }
} objects;
struct SpellManager
{
    std::map<unsigned, Spell> Spells;
    Spell const* GetSpellInfo(unsigned id) const
    {
        auto const found = Spells.find(id);
        return found == Spells.end() ? nullptr : &found->second;
    }
} spells;
auto* sObjectMgr = &objects;
auto* sSpellMgr = &spells;
bool Area52FeaturedCosmeticRewardSupported(unsigned id) { return id >= 100 && id <= 105; }
namespace Area52Build
{
NATIVE_VALIDATOR
}

std::string Shared(std::array<unsigned, 14> const& items)
{
    std::string result = "###AREA52_FEATURED_VANITY\n1:";
    for (unsigned i = 0; i < items.size(); ++i)
        result += (i ? "," : "") + std::to_string(items[i]);
    return result;
}
std::string Variant(std::array<unsigned, 14> const& items)
{
    std::string result = "###AREA52_FEATURED_SETS\n1;0,2,2";
    for (unsigned i = 0; i < 12; ++i)
        result += "," + std::to_string(items[i]);
    return result;
}

int main()
{
    using namespace Area52Build;
    FeaturedRewardItems output{};
    std::array<unsigned, 14> equipment{};
    objects.Items[931452].InventoryType = 17;
    objects.Items[931455].InventoryType = 14;
    equipment[9] = 931452;
    equipment[10] = 931455;
    for (bool variant : {false, true})
    {
        auto metadata = [&] { return variant ? Variant(equipment) : Shared(equipment); };
        assert(ValidateFeaturedRewards(metadata(), output));
        for (unsigned type : {13u, 22u, 23u})
        {
            objects.Items[931455].InventoryType = type;
            assert(!ValidateFeaturedRewards(metadata(), output));
        }
        objects.Items[931455].InventoryType = 14;
        equipment[0] = 931455;
        assert(!ValidateFeaturedRewards(metadata(), output));
        equipment[0] = 0;
        equipment[10] = 999999999;
        assert(!ValidateFeaturedRewards(metadata(), output));
        equipment[10] = 931455;
        assert(ValidateFeaturedRewards(metadata(), output));
    }
    objects.Items[20].Spells[0].SpellId = 20000;
    objects.Items[21].Spells[0].SpellId = 20001;
    spells.Spells[20000].Effects[0].ApplyAuraName = SPELL_AURA_MOUNTED;
    spells.Spells[20001].Effects[0].ApplyAuraName = SPELL_AURA_MOUNTED;
    spells.Spells[20001].Effects[1].ApplyAuraName = SPELL_AURA_MOD_INCREASE_MOUNTED_FLIGHT_SPEED;
    equipment[12] = 20;
    equipment[13] = 21;
    for (unsigned id = 100; id <= 105; ++id)
        objects.Items[id].InventoryType = id == 100 ? 4 : 0;
    std::string const cosmetics = "\n###AREA52_FEATURED_COSMETICS\n2:100,101,102,103,104,105";
    auto const full = Shared(equipment) + cosmetics + "\n" + Variant(equipment);
    assert(ValidateFeaturedRewards(full, output));
    assert(output[12] == 20 && output[13] == 21);
    for (unsigned i = 0; i < 6; ++i)
        assert(output[14 + i] == 100 + i);
    bool hidden = false;
    assert(ResolveFeaturedSet(full, 1, 1, 0, output, hidden));
    assert(output[12] == 20 && output[13] == 21 && output[19] == 105);
    equipment[13] = 20;
    assert(!ValidateFeaturedRewards(Shared(equipment) + cosmetics, output));
    equipment[13] = 21;
    objects.Items[102].InventoryType = 1;
    assert(!ValidateFeaturedRewards(Shared(equipment) + cosmetics, output));
    std::cout << "PASS actual native validator: shared/variant twohand shield, forbidden offhands, slots, mounts and six cosmetics\n";
}
