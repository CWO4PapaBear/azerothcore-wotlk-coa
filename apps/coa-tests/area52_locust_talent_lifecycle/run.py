import os
from pathlib import Path
import json,struct,subprocess,tempfile
ROOT=Path(os.environ.get('AREA52_LOCUST_SURVIVAL_SOURCE_ROOT',Path(__file__).resolve().parents[3]))
def function(text,name):
 start=text.index(name);begin=text.index('{',start);depth=1;end=begin+1
 while depth:
  depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
def main():
 rows=[(1093, [53620, 53621, 53622]), (489, [13958, 13970, 13971]), (491, [13975, 14062, 14063]), (711, [19485, 19487, 19488]), (928, [34494, 34496, 834494]), (499, [14113, 14114, 14115, 14116, 14117]), (592, [16513, 16514, 16515]), (3255, [5570]), (500, [14128, 14132, 14135]), (3165, [14185]), (843, [31221, 31222, 31223]), (1066, [53221, 53222, 53224]), (1044, [51625, 51626]), (849, [31228, 31229, 31230]), (919, [34455, 34459, 34460]), (1063, [53234, 53237, 53238]), (1065, [53215, 53216, 53217]), (1023, [48506, 48510, 48511]), (3367, [19506]), (1077, [53290, 53291, 53292]), (3721, [53209]), (925, [34485, 34486, 34487]), (715, [19507, 19508, 19509]), (835, [30902, 30903, 30904]), (1052, [51682, 58413]), (1067, [53241, 53243, 53244, 53245, 53246]), (937, [34948, 34949, 834949])]
 native=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text()
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 functions='\n'.join(function(native,name) for name in ('bool IsTalentRank(', 'bool CanLearnSpell(', 'static bool SynchronizeStewardTalentHelpers(', 'bool SynchronizeTalentRanks('))
 assert '_learnSpell(spellId, temporary, learnFromSkill, announce)' in function(player,'void Player::learnSpell(')
 restore=function(player,'void Player::_learnSpell(')
 a=restore.index('    if (uint32 nextSpell');b=restore.index('    // xinef: if we learn new spell',a)
 restore=restore[a:b]
 removal=player[player.index('    if (itr->second->specMask == 0 && (AscensionFreePick::'):]
 removal=removal[:removal.index('\n    {')].strip()[4:-1]
 cpp=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include <string>
#include <iostream>
using uint32=std::uint32_t;
constexpr unsigned SPEC_MASK_ALL=255, PLAYERSPELL_REMOVED=2;
struct SpellInfo { unsigned Id; bool passive=true; bool IsPassive() const { return passive; } bool HasAnyAura() const {return true;} };
struct SpellMgr { std::map<unsigned,unsigned> next; std::map<unsigned,SpellInfo> info;
 unsigned GetNextSpellInChain(unsigned id) { return next[id]; }
 SpellInfo const* GetSpellInfo(unsigned id) { return &info.at(id); }
 bool IsAdditionalTalentSpell(unsigned) { return false; }
} manager;
auto sSpellMgr=&manager;
struct State { unsigned State=0,specMask=1; bool IsInSpec(unsigned) const {return specMask!=0;} };
using PlayerSpellMap=std::map<unsigned,State*>;
struct Player {
 bool freepick=true,baseline=false,sharedChanged=false;unsigned sharedCalls=0; unsigned m_activeSpec=0; PlayerSpellMap m_spells;
 std::set<unsigned> approved,auras; std::vector<unsigned> order;
 ~Player(){for(auto [id,state]:m_spells)delete state;}
 bool HasSpell(unsigned id) const {auto it=m_spells.find(id);return it!=m_spells.end()&&it->second->State!=PLAYERSPELL_REMOVED&&it->second->specMask;}
 bool HasAura(unsigned id,unsigned=0) const {return auras.contains(id);}
 unsigned GetLevel() const {return 80;}
 bool IsInWorld() const {return true;}
 unsigned GetGUID() const {return 1;}
 bool IsNeedCastPassiveSpellAtLearn(SpellInfo const*) const {return true;}
 void RemoveAurasDueToSpell(unsigned id,unsigned){auras.erase(id);}
 void CastSpell(Player*,unsigned id,bool){if(manager.next.contains(id))for(auto [rank,next]:manager.next)auras.erase(rank);auras.insert(id);}
 void removeSpell(unsigned,unsigned,bool);
 void learnSpell(unsigned,bool=false);
};
namespace AscensionFreePick {
bool SynchronizeCarefulAim(Player*) { return false; }
std::set<unsigned> TalentSpells,ClassSpells;

bool SynchronizeSharedTalentBuffs(Player* p) {
 ++p->sharedCalls;
 for(auto id:TalentSpells)assert(p->HasSpell(id)==p->approved.contains(id));
 return p->sharedChanged;
}
std::vector<unsigned> SpecializationSpells;
struct Group {unsigned Parent;std::vector<unsigned> Children;};
std::vector<Group> LinkedSpellGroups;
bool Applies(Player const* p){return p->freepick;}
bool RacialSpell(Player const*,unsigned){return false;}
unsigned LinkedSpellRequiredLevel(unsigned){return 0;}
struct SpellLearningScope {static bool Allows(Player const* p,unsigned s){return p->approved.contains(s);}};
std::set<unsigned> KnownEntries(Player const* p){return p->approved;}
std::set<unsigned> SelectedSpells(std::set<unsigned> s){return s;}
std::set<unsigned> AuthorizedTalentSpells(Player const* p){return p->approved;}
FUNCTIONS
}
unsigned GetTalentSpellCost(unsigned id){return AscensionFreePick::TalentSpells.contains(id)?1:0;}
void Player::removeSpell(unsigned spell_id,unsigned,bool){
 auto itr=m_spells.find(spell_id);if(itr==m_spells.end()||!itr->second->specMask)return;
 itr->second->specMask=0;unsigned firstRankSpellId=spell_id;
 bool forget=baseline ? GetTalentSpellCost(firstRankSpellId)==0 : (REMOVAL);
 if(forget)itr->second->State=PLAYERSPELL_REMOVED;
 auras.erase(spell_id);
}
void Player::learnSpell(unsigned spellId,bool temporary){
 if(HasSpell(spellId))return;
 bool owned=m_spells.contains(spellId)&&m_spells[spellId]->State!=PLAYERSPELL_REMOVED;
 if(!(baseline&&owned)&&!AscensionFreePick::CanLearnSpell(this,spellId,temporary,owned))return;
 if(!m_spells.contains(spellId))m_spells[spellId]=new State;
 m_spells[spellId]->State=0;m_spells[spellId]->specMask=1;
 if(manager.info.at(spellId).passive)CastSpell(this,spellId,true);
 RESTORE
}
void select(Player& p,std::vector<unsigned> const& ranks,unsigned n){
 p.approved.clear();for(unsigned i=0;i<n;++i)p.approved.insert(ranks[i]);
 for(unsigned i=n;i<ranks.size();++i)p.removeSpell(ranks[i],255,false);
 for(unsigned i=0;i<n;++i)p.learnSpell(ranks[i]);
}
void check(Player const& p,std::vector<unsigned> const& ranks,unsigned n){
 for(unsigned i=0;i<ranks.size();++i)assert(p.HasSpell(ranks[i])==(i<n));
 if(n)assert(p.HasAura(ranks[n-1]));else assert(p.auras.empty());
}
int main(){
 std::vector<std::vector<unsigned>> catalog={CATALOG};
 unsigned cases=0;
 for(auto const& ranks:catalog){
  manager.next.clear();AscensionFreePick::TalentSpells={ranks.begin(),ranks.end()};AscensionFreePick::ClassSpells=AscensionFreePick::TalentSpells;
  for(unsigned i=0;i<ranks.size();++i){manager.info[ranks[i]]={ranks[i]};manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;}
  {Player old;old.baseline=true;select(old,ranks,ranks.size());select(old,ranks,0);select(old,ranks,1);assert(old.HasSpell(ranks.back()));}
  for(unsigned n=1;n<=ranks.size();++n){
   Player p;select(p,ranks,n);check(p,ranks,n);select(p,ranks,ranks.size());check(p,ranks,ranks.size());select(p,ranks,0);check(p,ranks,0);select(p,ranks,n);check(p,ranks,n);++cases;
   Player login;
   assert(login.approved.empty());
   login.approved={ranks.begin(),ranks.begin()+n};
   assert(AscensionFreePick::SynchronizeTalentRanks(&login));check(login,ranks,n);
   login.auras.clear();assert(AscensionFreePick::SynchronizeTalentRanks(&login));check(login,ranks,n);
   assert(!AscensionFreePick::SynchronizeTalentRanks(&login));
   Player dirty;select(dirty,ranks,ranks.size());dirty.approved={ranks.begin(),ranks.begin()+n};
   AscensionFreePick::SynchronizeTalentRanks(&dirty);check(dirty,ranks,n);assert(dirty.sharedCalls==1);assert(!AscensionFreePick::SynchronizeTalentRanks(&dirty));assert(dirty.sharedCalls==2);
   for(auto id:ranks)dirty.learnSpell(id);check(dirty,ranks,n);
   Player saved;saved.approved={ranks.begin(),ranks.begin()+n};for(auto id:ranks){saved.m_spells[id]=new State;saved.m_spells[id]->specMask=0;}saved.learnSpell(ranks[0]);assert(!saved.HasSpell(ranks.back())||n==ranks.size());
  }
  Player granted;granted.approved.insert(ranks.back());granted.learnSpell(ranks.back());AscensionFreePick::SynchronizeTalentRanks(&granted);assert(granted.HasSpell(ranks.back()));
  Player normal;normal.freepick=false;assert(AscensionFreePick::CanLearnSpell(&normal,ranks.back(),false,true));
 }
 {
  manager.info[20711]={20711};manager.next[20711]=0;AscensionFreePick::TalentSpells={20711};
  Player valid;valid.approved={20711};valid.m_spells[20711]=new State;valid.auras={20711,27727};
  assert(!AscensionFreePick::SynchronizeTalentRanks(&valid));assert(valid.HasAura(27727));
  valid.approved.clear();AscensionFreePick::SynchronizeTalentRanks(&valid);assert(!valid.HasAura(27727));
  assert(!AscensionFreePick::SynchronizeTalentRanks(&valid));
  Player stale;stale.auras={27727};AscensionFreePick::SynchronizeTalentRanks(&stale);assert(!stale.HasAura(27727));
  Player independent;independent.m_spells[27727]=new State;independent.auras={27727};
  AscensionFreePick::SynchronizeTalentRanks(&independent);assert(independent.HasAura(27727));
  Player other;other.freepick=false;other.auras={27727};assert(!AscensionFreePick::SynchronizeTalentRanks(&other));assert(other.HasAura(27727));
 }
 {
  manager.info[16899]={16899};manager.next[16899]=0;AscensionFreePick::TalentSpells={16899};
  Player valid;valid.approved={16899};valid.m_spells[16899]=new State;valid.auras={16899,16900};
  assert(!AscensionFreePick::SynchronizeTalentRanks(&valid));assert(valid.HasAura(16900));
  valid.approved.clear();AscensionFreePick::SynchronizeTalentRanks(&valid);assert(!valid.HasAura(16900));
  assert(!AscensionFreePick::SynchronizeTalentRanks(&valid));
  Player stale;stale.auras={16900};AscensionFreePick::SynchronizeTalentRanks(&stale);assert(!stale.HasAura(16900));
  Player independent;independent.m_spells[16900]=new State;independent.auras={16900};
  AscensionFreePick::SynchronizeTalentRanks(&independent);assert(independent.HasAura(16900));
  Player other;other.freepick=false;other.auras={16900};assert(!AscensionFreePick::SynchronizeTalentRanks(&other));assert(other.HasAura(16900));
 }
 for(auto [parent,helper]:{std::pair<unsigned,unsigned>{16513,816513},{16514,816514},{16515,816515},{31571,57529},{31572,57531},{52795,59887},{52797,59888},{52798,59889},{52799,59890},{52800,59891},{44400,966120},{44402,966121},{44403,966122},{44403,844405}}){
  manager.info[parent]={parent};manager.next[parent]=0;AscensionFreePick::TalentSpells={parent};
  Player selected;selected.approved={parent};selected.m_spells[parent]=new State;selected.auras={parent,helper};
  AscensionFreePick::SynchronizeTalentRanks(&selected);assert(selected.HasAura(helper));
  selected.approved.clear();AscensionFreePick::SynchronizeTalentRanks(&selected);assert(!selected.HasAura(helper));assert(!AscensionFreePick::SynchronizeTalentRanks(&selected));
  Player stale;stale.auras={helper};AscensionFreePick::SynchronizeTalentRanks(&stale);assert(!stale.HasAura(helper));
  Player independent;independent.m_spells[helper]=new State;independent.auras={helper};AscensionFreePick::SynchronizeTalentRanks(&independent);assert(independent.HasAura(helper));
  Player other;other.freepick=false;other.auras={helper};assert(!AscensionFreePick::SynchronizeTalentRanks(&other));assert(other.HasAura(helper)&&other.sharedCalls==0);
 }
 for(unsigned id:{5570u,14185u,19506u,53209u}){manager.info[id]={id,false};manager.next[id]=0;AscensionFreePick::TalentSpells={id};Player active;active.approved={id};assert(AscensionFreePick::SynchronizeTalentRanks(&active));assert(active.HasSpell(id)&&active.auras.empty());assert(!AscensionFreePick::SynchronizeTalentRanks(&active));active.approved.clear();assert(AscensionFreePick::SynchronizeTalentRanks(&active));assert(!active.HasSpell(id)&&active.auras.empty());}
 AscensionFreePick::TalentSpells.clear();AscensionFreePick::ClassSpells.clear();
 Player changed;changed.sharedChanged=true;assert(AscensionFreePick::SynchronizeTalentRanks(&changed)&&changed.sharedCalls==1);
 Player ability;ability.m_spells[999]=new State;assert(!AscensionFreePick::IsTalentRank(&ability,999));assert(AscensionFreePick::CanLearnSpell(&ability,999,false,true));
 std::cout<<"PASS catalog entries="<<catalog.size()<<" purchased-rank cases="<<cases<<" rank authorization and stale-record cases"<<std::endl;
}
'''
 cpp=cpp.replace('FUNCTIONS',functions).replace('REMOVAL',removal).replace('RESTORE',restore).replace('CATALOG',','.join('{'+','.join(map(str,r))+'}' for _,r in rows))
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(cpp)
  subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('Scope: production learning guard, rank restoration fragment, removal predicate and cleanup function; mocked Player/aura storage. Shared-helper boundary recorded after restored/stale rank reconciliation; return-change propagation and mode exclusion checked. Full graph separately qualified; no gameplay.')
if __name__=='__main__':main()
