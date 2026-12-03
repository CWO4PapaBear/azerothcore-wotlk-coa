from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
freepick = (root / 'src/server/coa/AscensionFreePick.cpp').read_text()
header = (root / 'src/server/coa/AscensionFreePick.h').read_text()
rules = (root / 'src/server/coa/AscensionFreePickRules.cpp').read_text()
book = (root / 'modules/mod-spellbook/src/spellbook.cpp').read_text()
trainer = (root / 'src/server/game/Entities/Creature/Trainer.cpp').read_text()

def method(text, signature):
    start = text.index(signature)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

code = r'''
#include <algorithm>
#include "Area52StewardSpellLevels.h"
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>
using uint32=std::uint32_t;
constexpr uint32 SPEC_MASK_ALL=255, SPELL_EFFECT_LEARN_SPELL=36, SPELL_EFFECT_TRIGGER_SPELL=64;
struct Setting { uint32 value=0; };
struct Player {
    bool applies=true,alive=true,inWorld=true;
    uint32 level=1,saves=0;
    std::set<uint32> spells,quests,enchants,racials;
    std::map<std::string,std::vector<Setting>> settings;
    bool HasSpell(uint32 s) const { return spells.contains(s); }
    bool IsInWorld() const { return inWorld; }
    bool IsAlive() const { return alive; }
    uint32 GetLevel() const { return level; }
    void learnSpell(uint32);
    void removeSpell(uint32 s,uint32,bool) { spells.erase(s); }
    void SaveToDB(bool,bool) { ++saves; }
    auto const& getRewardedQuests() const { return quests; }
    auto FindPlayerSettings(std::string const& key) const -> std::vector<Setting> const* {
        auto it=settings.find(key); return it==settings.end()?nullptr:&it->second;
    }
};
struct Effect { uint32 type=0,TriggerSpell=0; bool IsEffect(uint32 t) const { return type==t; } };
struct SpellInfo {
    uint32 BaseLevel=0,SpellLevel=0;
    std::vector<Effect> effects;
    uint32 Id=0;
    auto const& GetEffects() const { return effects; }
};
struct SpellMgr {
    std::map<uint32,uint32> next,first;
    std::map<uint32,SpellInfo> infos;
    uint32 GetNextSpellInChain(uint32 id) { return next[id]; }
    uint32 GetFirstSpellInChain(uint32 id) { return first.contains(id)?first[id]:id; }
    SpellInfo const* GetSpellInfo(uint32 id) { return infos.contains(id)?&infos.at(id):nullptr; }
} manager;
auto* sSpellMgr=&manager;
using SpellEntry=SpellInfo;struct Store{SpellEntry const* LookupEntry(unsigned){return nullptr;}}sSpellStore;
struct Quest {
    int cast=0; uint32 display=0;
    int GetRewSpellCast() const { return cast; }
    uint32 GetRewSpell() const { return display; }
};
struct ObjectMgr {
    std::map<uint32,Quest> quests;
    Quest const* GetQuestTemplate(uint32 id) { return quests.contains(id)?&quests.at(id):nullptr; }
} objects;
auto* sObjectMgr=&objects;
namespace AscensionMysticEnchant {
struct Grant { uint32 Enchant,Spell,Requires=0; };
Grant const* PistolRankGrant(uint32) { return nullptr; }
template<class F> bool ExactGrantPrerequisiteMet(Grant const&,F const&) { return false; }
std::vector<Grant> SpellGrants={{900,300}};
bool GrantsActive(Player const* p,uint32 e) { return p->enchants.contains(e); }
void SetGrantedSpell(Player* p,uint32,uint32 s,bool) { p->spells.insert(s); }
}
namespace AscensionFreePick {
struct Entry { uint32 AE,TE; std::vector<uint32> Spells; };
struct KnownEntry { uint32 EntryId,Rank; };
struct Catalog { std::map<uint32,Entry> Entries; } Data;
struct Linked { uint32 Parent; std::array<uint32,2> Children; };
std::vector<Linked> LinkedSpellGroups={{100,{200,0}}};
std::set<uint32> ClassSpells={100,101,102,200,201,300,301,400,401,500,501,600};
std::map<Player const*,std::vector<KnownEntry>> selections;
auto KnownEntries(Player const* p) { return selections[p]; }
bool Applies(Player const* p) { return p && p->applies; }
bool RacialSpell(Player const* p,uint32 s) { return p->racials.contains(s); }
'''
code += method(header, 'class SpellLearningScope') + ';\n'
code += rules[rules.index('thread_local SpellLearningScope'):rules.index('\nnamespace\n{')]
code += 'std::set<uint32> TalentSpells;bool IsTalentRank(Player const* p,uint32 id){return Applies(p) && TalentSpells.contains(id);} std::set<uint32> AuthorizedTalentSpells(Player const*); std::vector<uint32> SpecializationSpells;\n'
code += method(freepick, 'std::uint32_t LinkedSpellRequiredLevel(') + '\n'
for signature in ('void ExpandGrantedSpells(', 'std::set<std::uint32_t> SelectedSpells(', 'bool CanLearnSpell(',
                  'bool RemoveQuestGrantedClassSpells('):
    code += method(freepick, signature) + '\n'
code += 'std::set<uint32> AuthorizedTalentSpells(Player const* p){return SelectedSpells(KnownEntries(p));}\n'
code += method(header, 'struct RankUpgrade') + ';\n'
code += 'bool LearnRankUpgrade(Player*,std::uint32_t,bool save=true);\n'
for signature in ('std::vector<RankUpgrade> RankUpgrades(', 'bool LearnRankUpgrade(', 'std::uint32_t LearnAvailableRanks('):
    code += method(freepick, signature) + '\n'
code += r'''
}
void Player::learnSpell(uint32 s) {
    if (AscensionFreePick::CanLearnSpell(this,s,false,HasSpell(s))) spells.insert(s);
}
int main() {
    using namespace AscensionFreePick;
    @CASES@
}

'''
import struct,json
def rows(name):
    b=(Path('/data/dbc')/(name+'.dbc')).read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b)
    return [struct.unpack_from('<'+str(z//4)+'I',b,20+i*z) for i in range(n)]
spells={r[0]:r for r in rows('Spell')};chains={}
for r in rows('SpellRank'):chains.setdefault(r[1],{})[r[3]]=r[2]
for first,spell,rank in json.loads(Path(__file__).with_name('database-rank-chains.json').read_text()):
    existing=chains.setdefault(first,{})
    if rank in existing:assert existing[rank]==spell
    else:existing[rank]=spell
cases=[]
advancement={r[0]:r for r in rows("CharacterAdvancement")}
for entry,first,minimum in [(1312, 92155, 1), (2839, 5143, 1), (2864, 6117, 1), (2911, 8921, 4), (2674, 139, 6), (1195, 91634, 12), (2762, 1459, 14), (2791, 1953, 17), (2822, 2912, 20), (2717, 693, 21), (3043, 818045, 23), (2856, 5504, 24), (2956, 20484, 26), (2720, 698, 28), (1614, 954800, 32), (1211, 954523, 34), (2773, 1706, 34), (1602, 954803, 36), (1617, 955032, 40), (2972, 29166, 40), (3714, 51886, 42), (2698, 556, 44), (1369, 954711, 46), (2952, 20217, 46), (2919, 12051, 48), (2727, 759, 50), (2665, 118, 53), (2804, 2139, 55), (3015, 52127, 57), (3674, 48505, 60), (3659, 47788, 62), (2977, 30451, 64), (2794, 2006, 66), (2658, 66, 68), (2976, 30449, 70), (3009, 50769, 71), (2991, 33763, 72), (2705, 603, 74), (1318, 92161, 75), (2857, 5675, 75), (2668, 126, 76), (2782, 1804, 78), (3024, 55342, 80)]:
    chain=[v for k,v in sorted(chains.get(first,{1:first}).items())]
    assert chain[0]==first and all(x in spells for x in chain)
    setup='Data.Entries.clear();Data.Entries['+str(entry)+']={'+str(advancement[entry][14])+','+str(advancement[entry][15])+',{'+str(first)+'}};ClassSpells={'+','.join(map(str,chain))+'};LinkedSpellGroups.clear();AscensionMysticEnchant::SpellGrants.clear();manager.next.clear();manager.first.clear();manager.infos.clear();'
    for i,spell in enumerate(chain):
        r=spells[spell];setup+='manager.infos['+str(spell)+']={'+str(r[38])+','+str(r[39])+',{}};manager.first['+str(spell)+']='+str(first)+';'
        setup+='manager.infos['+str(spell)+'].Id='+str(spell)+';Area52StewardSpellLevels::Apply(&manager.infos['+str(spell)+'],true);'
        if i+1<len(chain):setup+='manager.next['+str(spell)+']='+str(chain[i+1])+';'
    setup+='TalentSpells={'+(str(first) if advancement[entry][15] else '')+'};'
    checks=''
    threshold=0
    for spell in chain:
        threshold=max(threshold,{955028:77,955029:80}.get(spell,max(spells[spell][38],spells[spell][39]))) if spell!=first else 0
        checks+='assert(p.HasSpell('+str(spell)+')=='+('true' if threshold==0 else '(level>='+str(threshold)+')')+');'
    cases.append('{'+setup+'for(unsigned level='+str(minimum)+';level<=80;++level){Player p;p.level=level;assert(!CanLearnSpell(&p,'+str(first)+',false,false));selections[&p]={{'+str(entry)+',1}};for(int load=0;load<2;++load){p.spells.clear();{auto allowed=SelectedSpells(KnownEntries(&p));SpellLearningScope scope(&p,allowed);p.learnSpell('+str(first)+');}LearnAvailableRanks(&p);'+checks+'assert(LearnAvailableRanks(&p)==0);}selections.erase(&p);assert(!CanLearnSpell(&p,'+str(first)+',false,false));}Player other;other.applies=false;other.level=80;selections[&other]={{'+str(entry)+',1}};assert(LearnAvailableRanks(&other)==0);selections.erase(&other);}')
code=code.replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as directory:
    out = Path(directory)
    (out / 'test.cpp').write_text(code)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', str(root / 'src/server/coa'), str(out / 'test.cpp'), '-o', str(out / 'test')], check=True)
    subprocess.run([str(out / 'test')], check=True)
print('PASS: all 43 assigned Steward ordinary and zero-TE active-talent ability selections and eligible rank chains restore repeatedly through native authorization; this does not test linked helper ownership or live gameplay.')
