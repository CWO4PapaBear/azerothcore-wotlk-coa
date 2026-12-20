from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root / 'modules/mod-manastorm-endless/src/ManastormCacheLoot.cpp').read_text()
start = source.index('        bool OnUse(')
end = source.index('{', start) + 1
depth = 1
while depth:
    depth += (source[end] == '{') - (source[end] == '}')
    end += 1
method = source[start:end].replace(' override', '')
guard_start = source.index('        static bool CanOpen(')
guard_end = source.index('        bool OnUse(', guard_start)
method = source[guard_start:guard_end].replace('static bool', 'bool') + method
program = r'''
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using uint32 = std::uint32_t;
using int32 = std::int32_t;
struct SpellCastTargets {};
constexpr int LOOT_CORPSE = 1;
bool realm = true, ready = true, stored = false, suitable = true, wearable = true;
unsigned opened = 0, warnings = 0, loaded = 0;
struct Item { bool m_lootGenerated = false; uint32 GetEntry() const { return 1987000; }
uint32 GetGUID() const { return 42; } };
constexpr int EQUIP_ERR_CANT_DO_RIGHT_NOW = 1;
bool locked = false;
bool IsManastormCacheLockedByReleaseStage(uint32) { return locked; }
struct Player {
    void SendEquipError(int, Item*, Item*) {}
    void SendSystemMessage(char const*) {}
    bool alive = true, combat = false; bool IsAlive() { return alive; }
bool IsInCombat() { return combat; } void* GetSession() { return nullptr; }
void SendLoot(uint32, int) { ++opened; } };
namespace Area52MysticRealm { bool UsesFreePickEngine() { return realm; } }
namespace Area52Build { struct Context { bool Ready; uint32 Roles = 8; };
Context GetCacheBuildContext(Player*) { return {ready}; } }
struct Storage { bool LoadStoredLoot(Item* item, Player*) { ++loaded;
if (stored) item->m_lootGenerated = true; return stored; } } storage;
Storage* sLootItemStorage = &storage;
struct ChatHandler { explicit ChatHandler(void*) {} void SendSysMessage(char const*) { ++warnings; } };
struct LootStoreItem { uint32 itemid = 1; bool needs_quest = false; std::vector<int> conditions; } entry;
struct Table { void CollectItems(std::vector<LootStoreItem const*>& out) const { out.push_back(&entry); } } table;
struct Store { Table const* GetLootFor(uint32) { return &table; } } LootTemplates_Item;
struct Gear {} gear;
struct Objects { Gear const* GetItemTemplate(uint32) { return &gear; } } objects;
Objects* sObjectMgr = &objects;
uint32 ResolvePreferredPrimaryStat(Player*) { return 1; }
uint32 PrimaryType(uint32 value) { return value; }
bool IsPersonalizedGearCandidate(Gear const*) { return true; }
bool PlayerCanUseGear(Player*, Gear const*) { return wearable; }
std::vector<int32> RewardAffixes(Gear const*) { return {1}; }
std::array<uint32,2> EvaluateReward(Gear const*, int32, uint32, uint32)
{ return {suitable ? 2u : 0u, 1}; }
void SanitizeStoredManastormCacheLoot(Player*, Item*) {}
@METHOD@
int main()
{
    Player player; Item item; SpellCastTargets target;
    locked = true;
    assert(OnUse(&player, &item, target) && opened == 0);
    locked = false;
    suitable = false;
    assert(!CanOpen(&player, &item));
    warnings = 0;
    assert(OnUse(&player, &item, target)); assert(opened == 0 && warnings == 1 && !item.m_lootGenerated);
    suitable = true; wearable = false;
    OnUse(&player, &item, target); assert(opened == 0 && warnings == 2);
    wearable = true; ready = false;
    OnUse(&player, &item, target); assert(opened == 0 && warnings == 3);
    ready = true;
    OnUse(&player, &item, target); assert(opened == 1);
    stored = true; suitable = false; ready = false;
    OnUse(&player, &item, target); assert(opened == 2 && item.m_lootGenerated);
    unsigned const loads = loaded;
    OnUse(&player, &item, target); assert(opened == 3 && loaded == loads);
    item.m_lootGenerated = false; stored = false; realm = false;
    OnUse(&player, &item, target); assert(opened == 4 && loaded == loads);
    player.combat = true;
    OnUse(&player, &item, target); assert(opened == 4);
}
'''.replace('@METHOD@', method)
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'opening.cpp').write_text(program)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', str(path / 'opening.cpp'),
                    '-o', str(path / 'opening')], check=True)
    subprocess.run([str(path / 'opening')], check=True)
print('PASS actual OnUse: no-fit retention, build readiness, saved/generated loot preservation and realm isolation')
