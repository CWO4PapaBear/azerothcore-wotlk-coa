from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
def body(signature):
 start=s.index(signature);end=s.index('{',start)+1;depth=1
 while depth:
  depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end]
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>
#include "AscensionFreePickLinkedSpells.h"
#include "Area52CompanionTraining.h"
using uint32=std::uint32_t;constexpr uint32 SPEC_MASK_ALL=255, SKILL_RUNEFORGING=776;
struct Setting{uint32 value=0;};struct Session{bool logout=false;bool PlayerLogout(){return logout;}};
struct Player{
 std::set<uint32> skills;unsigned skillWrites=0;
 bool HasSkill(uint32 id){return skills.contains(id);}
 void LearnDefaultSkill(uint32 id,uint32){skills.insert(id);++skillWrites;}
 void SetSkill(uint32 id,uint32,uint32 value,uint32){assert(!value);skills.erase(id);++skillWrites;}

 bool applies=true,world=true;uint32 level=80;Session session;std::set<uint32> spells;std::map<std::string,Setting> settings;
 bool IsInWorld(){return world;}Session* GetSession(){return &session;}uint32 GetLevel(){return level;}
 bool HasSpell(uint32 id){return spells.contains(id);}void learnSpell(uint32 id){spells.insert(id);}void removeSpell(uint32 id,uint32,bool){spells.erase(id);}
 Setting GetPlayerSetting(std::string const& k,uint32){return settings[k];}
 void UpdatePlayerSetting(std::string const& k,uint32,uint32 v){settings[k].value=v;}
};
struct SpellInfo{uint32 BaseLevel=0,SpellLevel=0;};struct Manager{std::map<uint32,SpellInfo> rows;SpellInfo const* GetSpellInfo(uint32 id){return rows.contains(id)?&rows.at(id):nullptr;}}manager;auto* sSpellMgr=&manager;
namespace AscensionFreePick{
struct Entry{std::vector<uint32> Spells;};struct Pick{uint32 EntryId,Rank;};struct Catalog{std::map<uint32,Entry> Entries;}Data;
std::map<Player*,std::vector<Pick>> picks;std::set<uint32> ClassSpells;
auto KnownEntries(Player* p){return picks[p];}bool Applies(Player* p){return p&&p->applies;}
bool SynchronizeTalentRanks(Player*){return false;}
struct SpellLearningScope{SpellLearningScope(Player*,std::set<uint32> const&) {}};
@LEVEL@
@SYNC@
}
int main(){using namespace AscensionFreePick;
 ClassSpells={91634,818045};Data.Entries[1195]={{91634}};Data.Entries[3043]={{818045}};
 for(auto s:{91631u,91633u,91652u,109982u})manager.rows[s]={};
 Player p;p.spells={91634};picks[&p]={{1195,1}};
 assert(SynchronizeLinkedSpells(&p));for(auto s:{91631u,91633u,91652u,109982u})assert(p.HasSpell(s));assert(!SynchronizeLinkedSpells(&p));
 p.spells.erase(91631);assert(SynchronizeLinkedSpells(&p));assert(p.HasSpell(91631));
 p.spells.erase(91634);picks[&p].clear();assert(SynchronizeLinkedSpells(&p));for(auto s:{91631u,91633u,91652u,109982u})assert(!p.HasSpell(s));assert(!SynchronizeLinkedSpells(&p));
 p.spells.insert(91634);picks[&p]={{1195,1}};assert(SynchronizeLinkedSpells(&p));
 Player independent;independent.spells={91634,91631};picks[&independent]={{1195,1}};SynchronizeLinkedSpells(&independent);independent.spells.erase(91634);picks[&independent].clear();SynchronizeLinkedSpells(&independent);assert(independent.HasSpell(91631));assert(!independent.HasSpell(91633));
 for(auto portal:Area52CompanionTraining::Spells){Player trained;trained.spells={818045};picks[&trained]={{3043,1}};trained.settings["core.freepick.companion."+std::to_string(portal)].value=1;assert(SynchronizeLinkedSpells(&trained));assert(trained.HasSpell(portal));assert(!SynchronizeLinkedSpells(&trained));trained.spells.erase(818045);picks[&trained].clear();assert(SynchronizeLinkedSpells(&trained));assert(!trained.HasSpell(portal));}
 Player other;other.applies=false;other.spells={91634};assert(!SynchronizeLinkedSpells(&other));assert(!other.HasSpell(91631));other.applies=true;other.session.logout=true;assert(!SynchronizeLinkedSpells(&other));other.session.logout=false;other.world=false;assert(!SynchronizeLinkedSpells(&other));
 ClassSpells.insert(84866);Data.Entries[1151]={{84866}};manager.rows[92839]={};manager.rows[92840]={};Player primary;primary.spells={84866};picks[&primary]={{1151,1}};assert(SynchronizeLinkedSpells(&primary));assert(primary.HasSpell(92839)&&primary.HasSpell(92840));assert(!SynchronizeLinkedSpells(&primary));primary.spells.erase(92839);assert(SynchronizeLinkedSpells(&primary)&&primary.HasSpell(92839));primary.spells.erase(84866);picks[&primary].clear();assert(SynchronizeLinkedSpells(&primary));assert(!primary.HasSpell(92839)&&!primary.HasSpell(92840));Player independentPrimary;independentPrimary.spells={84866,92839};picks[&independentPrimary]={{1151,1}};SynchronizeLinkedSpells(&independentPrimary);independentPrimary.spells.erase(84866);picks[&independentPrimary].clear();SynchronizeLinkedSpells(&independentPrimary);assert(independentPrimary.HasSpell(92839)&&!independentPrimary.HasSpell(92840));

}
'''.replace('@LEVEL@',body('std::uint32_t LinkedSpellRequiredLevel(')).replace('@SYNC@',body('bool SynchronizeLinkedSpells('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS production linked ownership: four Dragonkin helpers fresh/repeated/missing repair/unlearn/relearn, preexisting independent spell preserved, all26 trained Portal Mastery spells restore/remove, othermode/logout/outofworld guards. Learning authorization, talent sync, DB persistence and full pet engine remain adapter limits.')
