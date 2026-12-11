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
 constexpr uint32 parent=53428;ClassSpells={parent};Data.Entries[1]={{parent}};
 for(auto rune:Area52CompanionTraining::Runes)manager.rows[rune]={72,72};
 Player p;p.level=71;p.spells={parent};picks[&p]={{1,1}};
 assert(SynchronizeLinkedSpells(&p));assert(p.HasSkill(776));assert(p.skillWrites==1);
 for(auto rune:Area52CompanionTraining::Runes)assert(p.HasSpell(rune));
 assert(!SynchronizeLinkedSpells(&p));assert(p.skillWrites==1);
 p.skills.clear();assert(SynchronizeLinkedSpells(&p));assert(p.HasSkill(776));
 for(auto rune:Area52CompanionTraining::Runes){
  manager.rows[rune]={};p.settings["core.freepick.companion."+std::to_string(rune)].value=1;
 }
 assert(!SynchronizeLinkedSpells(&p));for(auto rune:Area52CompanionTraining::Runes)assert(p.HasSpell(rune));
 p.spells.erase(parent);picks[&p].clear();assert(SynchronizeLinkedSpells(&p));assert(!p.HasSkill(776));
 for(auto rune:Area52CompanionTraining::Runes)assert(!p.HasSpell(rune));
 assert(!SynchronizeLinkedSpells(&p));
 p.spells.insert(parent);picks[&p]={{1,1}};assert(SynchronizeLinkedSpells(&p));assert(p.HasSkill(776));
 for(auto rune:Area52CompanionTraining::Runes)assert(p.HasSpell(rune));
 Player existing;existing.spells={parent};existing.skills={776};assert(SynchronizeLinkedSpells(&existing));for(auto rune:Area52CompanionTraining::Runes)assert(existing.HasSpell(rune));assert(!SynchronizeLinkedSpells(&existing));assert(!existing.skillWrites);
 Player other;other.spells={parent};other.applies=false;assert(!SynchronizeLinkedSpells(&other));assert(!other.HasSkill(776));
 other.applies=true;other.world=false;assert(!SynchronizeLinkedSpells(&other));assert(!other.HasSkill(776));
 other.world=true;other.session.logout=true;assert(!SynchronizeLinkedSpells(&other));assert(!other.HasSkill(776));
 Player stale;stale.skills={776};assert(SynchronizeLinkedSpells(&stale));assert(!stale.HasSkill(776));
}

'''.replace('@LEVEL@',body('std::uint32_t LinkedSpellRequiredLevel(')).replace('@SYNC@',body('bool SynchronizeLinkedSpells('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS Runeforging skill lifecycle: learn, existing-character recovery, repeat, unlearn/relearn, trained recipes, all ten recipes at level71 without trainer history, including former level72 lessons, existing skill and realm/session guards; native client UI and live enchanting not executed.')
