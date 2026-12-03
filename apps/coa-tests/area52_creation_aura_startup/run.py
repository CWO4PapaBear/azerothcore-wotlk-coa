import argparse
import json
from pathlib import Path
import subprocess
import tempfile

from types import SimpleNamespace
args=SimpleNamespace(source=str(Path(__file__).resolve().parents[3]))
coa = Path(args.source) / 'src/server/coa'

def function(text, signature):
    start = text.index(signature)
    first = text.index('{', start)
    depth = 1
    end = first + 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

compat = (coa / 'AscensionCompat.cpp').read_text()
resolver = function(compat, 'static uint32 ResolveCosmeticSpell(')
validator = function((coa / 'Area52FeaturedRewardValidation.h').read_text(),
                     'inline bool ValidateFeaturedRewards(')
assert compat.index('LoadFeaturedAuraAppearances();') > compat.index('itemAppearances.Load(')
assert 'if (appearancesLoaded && itemAppearancesLoaded)\n    {\n        LoadFeaturedAuraAppearances();' in compat
main = (Path(args.source) / 'src/server/apps/worldserver/Main.cpp').read_text()
world = (Path(args.source) / 'src/server/game/World/World.cpp').read_text()
assert main.index('sWorld->SetInitialWorldSettings();') < main.index('sScriptMgr->OnStartup();')
assert world.index('sSpellMgr->LoadSpellInfoStore();') < world.index('sObjectMgr->LoadItemTemplates();')
startup = function(compat, 'void OnStartup() override')
assert startup.index('AscensionFreePick::Initialize(') < startup.index('LoadClientData();')
assert compat.index('state.OwnedVanityItems.insert(result->Fetch()[0].Get<uint32>());') < compat.index('    GrantStarterVanityItems(player, state);')
assert '    GrantStarterVanityItems(player, state);\n    SynchronizeOwnedFeaturedAuraAppearances(player, state);' in compat
source = r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <unordered_set>
#include <vector>
#include "Area52FeaturedRewards.h"
#include "Area52CreationPreview.h"
using uint32 = std::uint32_t;
constexpr int EFFECT_0 = 0, EFFECT_1 = 1, EFFECT_2 = 2;
constexpr int SPELL_EFFECT_TRIGGER_SPELL = 64, SPELL_AURA_DUMMY = 4;
constexpr int SPELL_AURA_MOD_SCALE = 61, SPELL_AURA_PROC_TRIGGER_SPELL = 42;
constexpr int INVTYPE_2HWEAPON = 17;
struct SpellEffectInfo
{
    uint32 Effect = 0, ApplyAuraName = 0, TriggerSpell = 0;
    bool IsAura() const { return Effect == 6; }
};
struct SpellInfo { std::array<SpellEffectInfo, 3> Effects{}; };
struct ItemSpell { uint32 SpellId = 0; };
struct ItemTemplate { uint32 InventoryType = 0; std::array<ItemSpell, 5> Spells{}; };
struct ObjectMgr
{
    std::map<uint32, ItemTemplate> items;
    ItemTemplate const* GetItemTemplate(uint32 id) const
    { auto it = items.find(id); return it == items.end() ? nullptr : &it->second; }
} objectMgr;
struct SpellMgr
{
    std::map<uint32, SpellInfo> spells;
    SpellInfo const* GetSpellInfo(uint32 id) const
    { auto it = spells.find(id); return it == spells.end() ? nullptr : &it->second; }
} spellMgr;
auto* sObjectMgr = &objectMgr;
auto* sSpellMgr = &spellMgr;
namespace Area52MysticRealm
{
    bool enabled = false;
    bool UsesFreePickEngine() { return enabled; }
}
bool Area52FeaturedCosmeticRewardSupported(uint32) { return false; }
namespace Area52Build
{
constexpr std::array<uint32, 0> FeaturedVanityFlyingItems{}, FeaturedVanityGroundItems{};
void FeaturedMountSpells(uint32, std::set<uint32>&, bool&, bool&) {}
VALIDATOR
}
struct AppearanceInfo
{
    uint32 SourceItem = 0, PrimaryCategory = 0, SecondaryCategory = 0;
    uint32 TertiaryCategory = 0, EnchantId = 0, CosmeticSpell = 0;
};
struct Player { bool area52 = false; };
namespace AscensionFreePick
{
    bool Applies(Player* player) { return player && player->area52; }
}
struct PlayerCollectionState
{
    std::set<uint32> OwnedVanityItems, CollectedAppearances;
    uint32 writes = 0;
};
struct Service
{
    std::map<uint32, AppearanceInfo> _appearances;
    std::map<uint32, uint32> _itemAppearances;
    std::vector<uint32> _allAppearanceIds;
    void CollectItemAppearance(Player*, PlayerCollectionState& state, uint32 item, bool notify)
    {
        assert(!notify);
        if (state.CollectedAppearances.insert(_itemAppearances.at(item)).second)
            ++state.writes;
    }
    RESOLVER
#include "Area52FeaturedAuraAppearances.inc"
};
int main()
{
    using namespace Area52Build;
    assert(FeaturedAuras.size() == 106);
    std::set<uint32> items, appearances;
    for (auto const& aura : FeaturedAuras)
    {
        assert(items.insert(aura.Item).second && appearances.insert(aura.Appearance).second);
        objectMgr.items[aura.Item].Spells[0].SpellId = 55884;
        objectMgr.items[aura.Item].Spells[1].SpellId = aura.Effect;
        spellMgr.spells[aura.Effect].Effects[0] = {6, 4, 0};
        auto description = std::string("###AREA52_FEATURED_AURA\n1:") + std::to_string(aura.Item);
        uint32 parsed = 0;
        assert(ReadFeaturedAura(description, parsed) && parsed == aura.Item);
        FeaturedRewardItems rewards{};
        assert(ValidateFeaturedRewards(description, rewards) && rewards[14] == aura.Item);
        CreationPreviewRow preview{};
        assert(ProjectCreationPreview(preview, description) && preview[11] == aura.Effect);
        objectMgr.items[aura.Item].Spells[1].SpellId = 1;
        assert(!ValidateFeaturedRewards(description, rewards));
        objectMgr.items[aura.Item].Spells[1].SpellId = aura.Effect;
    }
    for (auto const& bad : {"###AREA52_FEATURED_AURA\n1:1", "###AREA52_FEATURED_AURA\n1:558679x",
        "###AREA52_FEATURED_AURA\n1:-1", "###AREA52_FEATURED_AURA\n2:558679",
        "x###AREA52_FEATURED_AURA\n1:558679", "###AREA52_FEATURED_AURA\n1:0\n###AREA52_FEATURED_AURA\n1:0"})
    {
        uint32 parsed = 0;
        assert(!ReadFeaturedAura(bad, parsed));
        CreationPreviewRow preview{};
        assert(!ProjectCreationPreview(preview, bad));
    }
    Service service;
    service.LoadFeaturedAuraAppearances();
    assert(service._appearances.empty() && service._itemAppearances.empty());
    Area52MysticRealm::enabled = true;
    auto allItems = objectMgr.items;
    objectMgr.items.clear();
    service.LoadFeaturedAuraAppearances();
    assert(service._appearances.empty() && service._itemAppearances.empty());
    objectMgr.items = allItems;
    service.LoadFeaturedAuraAppearances();
    assert(service._appearances.size() == 106 && service._itemAppearances.size() == 106);
    service.LoadFeaturedAuraAppearances();
    assert(service._allAppearanceIds.size() == 106);
    auto const& aura = FeaturedAuras.front();
    auto checkRejected = [&]()
    {
        Service test;
        test.LoadFeaturedAuraAppearances();
        assert(!test._itemAppearances.contains(aura.Item));
    };
    auto savedItem = objectMgr.items[aura.Item];
    objectMgr.items.erase(aura.Item);
    checkRejected();
    objectMgr.items[aura.Item] = savedItem;
    objectMgr.items[aura.Item].Spells[0].SpellId = 1;
    checkRejected();
    objectMgr.items[aura.Item] = savedItem;
    objectMgr.items[aura.Item].InventoryType = 1;
    checkRejected();
    objectMgr.items[aura.Item] = savedItem;
    auto savedSpell = spellMgr.spells[aura.Effect];
    spellMgr.spells.erase(aura.Effect);
    checkRejected();
    spellMgr.spells[aura.Effect] = savedSpell;
    spellMgr.spells[aura.Effect].Effects[1].Effect = 6;
    checkRejected();
    spellMgr.spells[aura.Effect] = savedSpell;
    Service collision;
    collision._appearances[aura.Appearance] = {17, 1, 2, 3, 0, 17};
    collision.LoadFeaturedAuraAppearances();
    assert(!collision._itemAppearances.contains(aura.Item));
    assert(collision._appearances[aura.Appearance].PrimaryCategory == 1);
    Service mapped;
    mapped._itemAppearances[aura.Item] = 999;
    mapped.LoadFeaturedAuraAppearances();
    assert(mapped._itemAppearances[aura.Item] == 999);
    Service existing;
    existing._appearances[aura.Appearance] = service._appearances[aura.Appearance];
    existing.LoadFeaturedAuraAppearances();
    assert(existing._itemAppearances[aura.Item] == aura.Appearance);
    assert(existing._allAppearanceIds.size() == 105);
    Player player;
    PlayerCollectionState owned;
    owned.OwnedVanityItems.insert(aura.Item);
    service.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    assert(owned.CollectedAppearances.empty() && owned.writes == 0);
    player.area52 = true;
    PlayerCollectionState unowned;
    service.SynchronizeOwnedFeaturedAuraAppearances(&player, unowned);
    assert(unowned.CollectedAppearances.empty() && unowned.writes == 0);
    collision.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    mapped.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    assert(owned.CollectedAppearances.empty() && owned.writes == 0);
    Service wrongEffect = service;
    wrongEffect._appearances[aura.Appearance].CosmeticSpell = 1;
    wrongEffect.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    assert(owned.CollectedAppearances.empty() && owned.writes == 0);
    service.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    assert(owned.CollectedAppearances.size() == 1 && owned.CollectedAppearances.contains(aura.Appearance));
    assert(owned.writes == 1 && owned.OwnedVanityItems.size() == 1);
    service.SynchronizeOwnedFeaturedAuraAppearances(&player, owned);
    assert(owned.writes == 1 && owned.CollectedAppearances.size() == 1);
}
'''.replace('VALIDATOR', validator).replace('RESOLVER', resolver)
with tempfile.TemporaryDirectory(prefix='area52-aura-native-') as directory:
    folder = Path(directory)
    (folder / 'test.cpp').write_text(source)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', str(coa),
                    str(folder / 'test.cpp'), '-o', str(folder / 'test')], check=True)
    subprocess.run([str(folder / 'test')], check=True)
print(json.dumps({'result': 'passed', 'catalog_count': 106,
    'scope': 'production parser, reward aura validation, creation projection, cosmetic resolver and supplement method',
    'limits': 'in-memory item/spell/map and persistence helper adapters; mount branches stubbed; no database, client, gameplay or world startup execution'}))
