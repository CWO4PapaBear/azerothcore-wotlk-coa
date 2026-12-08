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
 ClassSpells={890,818045};Data.Entries[1205]={{890}};Data.Entries[3043]={{818045}};
 for(auto s:{884u,887u,892u,109981u})manager.rows[s]={};
 Player p;p.spells={890};picks[&p]={{1205,1}};
 assert(SynchronizeLinkedSpells(&p));for(auto s:{884u,887u,892u,109981u})assert(p.HasSpell(s));assert(!SynchronizeLinkedSpells(&p));
 p.spells.erase(884);assert(SynchronizeLinkedSpells(&p));assert(p.HasSpell(884));
 p.spells.erase(890);picks[&p].clear();assert(SynchronizeLinkedSpells(&p));for(auto s:{884u,887u,892u,109981u})assert(!p.HasSpell(s));assert(!SynchronizeLinkedSpells(&p));
 p.spells.insert(890);picks[&p]={{1205,1}};assert(SynchronizeLinkedSpells(&p));
 Player independent;independent.spells={890,884};picks[&independent]={{1205,1}};SynchronizeLinkedSpells(&independent);independent.spells.erase(890);picks[&independent].clear();SynchronizeLinkedSpells(&independent);assert(independent.HasSpell(884));assert(!independent.HasSpell(887));
 for(auto portal:Area52CompanionTraining::Spells){Player trained;trained.spells={818045};picks[&trained]={{3043,1}};trained.settings["core.freepick.companion."+std::to_string(portal)].value=1;assert(SynchronizeLinkedSpells(&trained));assert(trained.HasSpell(portal));assert(!SynchronizeLinkedSpells(&trained));trained.spells.erase(818045);picks[&trained].clear();assert(SynchronizeLinkedSpells(&trained));assert(!trained.HasSpell(portal));}
ClassSpells.insert(2842);Data.Entries[2818]={{2842}};manager.rows[202823]={30,30};manager.rows[203408]={20,20};manager.rows[205761]={24,24};manager.rows[208679]={20,20};manager.rows[2013219]={32,32};manager.rows[2026785]={60,60};for(unsigned level=1;level<=80;++level){Player poison;poison.level=level;poison.spells={2842};picks[&poison]={{2818,1}};SynchronizeLinkedSpells(&poison);assert(poison.HasSpell(202823)==(level>=30));assert(poison.HasSpell(203408)==(level>=20));assert(poison.HasSpell(205761)==(level>=24));assert(poison.HasSpell(208679)==(level>=20));assert(poison.HasSpell(2013219)==(level>=32));assert(poison.HasSpell(2026785)==(level>=60));assert(!SynchronizeLinkedSpells(&poison));poison.spells.erase(2842);picks[&poison].clear();SynchronizeLinkedSpells(&poison);for(auto child:{208679u,203408u,205761u,202823u,2013219u,2026785u})assert(!poison.HasSpell(child));picks.erase(&poison);}

 for(auto parent:{965200u,965202u}){ClassSpells.insert(parent);Data.Entries[parent]={{parent}};for(auto const&group:LinkedSpellGroups)if(group.Parent==parent)for(auto child:group.Children)if(child)manager.rows[child]={};Player beast;beast.spells={parent};picks[&beast]={{parent,1}};assert(SynchronizeLinkedSpells(&beast));for(auto const&group:LinkedSpellGroups)if(group.Parent==parent){for(auto child:group.Children)if(child)assert(beast.HasSpell(child));assert(!beast.HasSpell(6991));assert(!SynchronizeLinkedSpells(&beast));beast.spells.erase(parent);picks[&beast].clear();assert(SynchronizeLinkedSpells(&beast));for(auto child:group.Children)if(child)assert(!beast.HasSpell(child));}picks.erase(&beast);}
 Player other;other.applies=false;other.spells={890};assert(!SynchronizeLinkedSpells(&other));assert(!other.HasSpell(884));other.applies=true;other.session.logout=true;assert(!SynchronizeLinkedSpells(&other));other.session.logout=false;other.world=false;assert(!SynchronizeLinkedSpells(&other));
}
'''.replace('@LEVEL@',body('std::uint32_t LinkedSpellRequiredLevel(')).replace('@SYNC@',body('bool SynchronizeLinkedSpells('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS production linked ownership: five Beast helpers plus AutoShot75, four EnslaveDemon helpers and six Poison grants across levels1–80 fresh/repeated/missing repair/unlearn/relearn, preexisting independent spell preserved, all26 trained Portal Mastery spells restore/remove, othermode/logout/outofworld guards. Learning authorization, talent sync, DB persistence and full pet engine remain adapter limits.')
