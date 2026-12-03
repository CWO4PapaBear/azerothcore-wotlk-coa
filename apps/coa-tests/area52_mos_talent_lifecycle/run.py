from pathlib import Path
import json,struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def function(text,name):
 start=text.index(name);begin=text.index('{',start);depth=1;end=begin+1
 while depth:
  depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
def main():
 rows=[(481, [13732, 13863]), (502, [14144, 14148]), (505, [14162, 14163, 14164]), (945, [14165, 14166]), (655, [17810, 17811, 17812]), (500, [14128, 14132, 14135]), (654, [18094, 18095]), (667, [18427, 18428, 18429, 61330, 61331]), (3204, [15473]), (646, [17959, 59738, 59739, 59740, 59741]), (825, [30812, 30813, 30814, 830815, 830816]), (690, [47245, 47246]), (3128, [23881]), (662, [63108, 863108]), (838, [31124, 31126]), (816, [30293, 30295, 30296]), (815, [30288, 30289, 30290]), (1119, [58435, 858435, 858436]), (977, [47201, 47202, 47203]), (640, [17793, 17796, 17801, 17802, 17803]), (3680, [48181]), (3162, [14177]), (840, [32601, 832601, 832602]), (901, [33589, 33590, 33591]), (1281, [51459, 51462, 51463, 51464, 51465]), (1238, [49140, 49661, 49662, 49663, 49664]), (1253, [49206])]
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
 if(n&&manager.info.at(ranks[n-1]).passive)assert(p.HasAura(ranks[n-1]));else assert(p.auras.empty());
}
int main(){
 std::vector<std::vector<unsigned>> catalog={CATALOG};
 unsigned cases=0;
 for(auto const& ranks:catalog){
  manager.next.clear();AscensionFreePick::TalentSpells={ranks.begin(),ranks.end()};AscensionFreePick::ClassSpells=AscensionFreePick::TalentSpells;
  for(unsigned i=0;i<ranks.size();++i){manager.info[ranks[i]]={ranks[i],ranks[i]!=15473&&ranks[i]!=23881&&ranks[i]!=48181&&ranks[i]!=14177&&ranks[i]!=49206};manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;}
  {Player old;old.baseline=true;select(old,ranks,ranks.size());select(old,ranks,0);select(old,ranks,1);assert(old.HasSpell(ranks.back()));}
  for(unsigned n=1;n<=ranks.size();++n){
   Player p;select(p,ranks,n);check(p,ranks,n);select(p,ranks,ranks.size());check(p,ranks,ranks.size());select(p,ranks,0);check(p,ranks,0);select(p,ranks,n);check(p,ranks,n);++cases;
   Player login;
   assert(login.approved.empty());
   login.approved={ranks.begin(),ranks.begin()+n};
   assert(AscensionFreePick::SynchronizeTalentRanks(&login));check(login,ranks,n);
   login.auras.clear();assert(AscensionFreePick::SynchronizeTalentRanks(&login)==manager.info.at(ranks[n-1]).passive);check(login,ranks,n);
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
 for(auto [parent,helper]:{std::pair<unsigned,unsigned>{30288,830288},{30289,830289},{30290,830290},{31571,57529},{31572,57531},{52795,59887},{52797,59888},{52798,59889},{52799,59890},{52800,59891},{44400,966120},{44402,966121},{44403,966122},{44403,844405}}){
  manager.info[parent]={parent};manager.next[parent]=0;AscensionFreePick::TalentSpells={parent};
  Player selected;selected.approved={parent};selected.m_spells[parent]=new State;selected.auras={parent,helper};
  AscensionFreePick::SynchronizeTalentRanks(&selected);assert(selected.HasAura(helper));
  selected.approved.clear();AscensionFreePick::SynchronizeTalentRanks(&selected);assert(!selected.HasAura(helper));assert(!AscensionFreePick::SynchronizeTalentRanks(&selected));
  Player stale;stale.auras={helper};AscensionFreePick::SynchronizeTalentRanks(&stale);assert(!stale.HasAura(helper));
  Player independent;independent.m_spells[helper]=new State;independent.auras={helper};AscensionFreePick::SynchronizeTalentRanks(&independent);assert(independent.HasAura(helper));
  Player other;other.freepick=false;other.auras={helper};assert(!AscensionFreePick::SynchronizeTalentRanks(&other));assert(other.HasAura(helper)&&other.sharedCalls==0);
 }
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
