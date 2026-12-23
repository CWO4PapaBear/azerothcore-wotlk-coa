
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
 bool freepick=true,baseline=false,sharedChanged=false,inWorld=true;unsigned sharedCalls=0; unsigned m_activeSpec=0; PlayerSpellMap m_spells;
 std::set<unsigned> approved,auras,activeGrants; std::vector<unsigned> order;
 ~Player(){for (auto [id,state]:m_spells)delete state;}
 bool HasSpell(unsigned id) const {auto it=m_spells.find(id);return it!=m_spells.end()&&it->second->State!=PLAYERSPELL_REMOVED&&it->second->specMask;}
 bool HasActiveSpell(unsigned id) const {return HasSpell(id);}
 bool HasAura(unsigned id,unsigned=0) const {return auras.contains(id);}
 unsigned GetLevel() const {return 80;}
 bool IsInWorld() const {return inWorld;}
 unsigned GetGUID() const {return 1;}
 bool IsNeedCastPassiveSpellAtLearn(SpellInfo const*) const {return true;}
 void RemoveAurasDueToSpell(unsigned id,unsigned){auras.erase(id);}
 void CastSpell(Player*,unsigned id,bool){if (manager.next.contains(id))for (auto [rank,next]:manager.next)auras.erase(rank);auras.insert(id);}
 void removeSpell(unsigned,unsigned,bool);
 void learnSpell(unsigned,bool=false);
};
namespace AscensionMysticEnchant {
struct Grant { unsigned Enchant,Spell; };
inline std::vector<Grant> SpellGrants;
bool GrantsActive(Player const* p,unsigned enchant){return p->activeGrants.contains(enchant);}
}
namespace AscensionFreePick {
bool SynchronizeCarefulAim(Player*) { return false; }
bool SynchronizeTalentProcHelpers(Player*) { return false; }
std::set<unsigned> TalentSpells,ClassSpells;

bool SynchronizeSharedTalentBuffs(Player* p) {
 ++p->sharedCalls;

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
void ExpandGrantedSpells(std::set<unsigned>&,bool) {}
FUNCTIONS
}
unsigned GetTalentSpellCost(unsigned id){return AscensionFreePick::TalentSpells.contains(id)?1:0;}
void Player::removeSpell(unsigned spell_id,unsigned,bool){
 auto itr=m_spells.find(spell_id);if (itr==m_spells.end()||!itr->second->specMask)return;
 itr->second->specMask=0;unsigned firstRankSpellId=spell_id;
 bool forget=baseline ? GetTalentSpellCost(firstRankSpellId)==0 : (REMOVAL);
 if (forget)itr->second->State=PLAYERSPELL_REMOVED;
 auras.erase(spell_id);
}
void Player::learnSpell(unsigned spellId,bool temporary){
 if (HasSpell(spellId))return;
 bool owned=m_spells.contains(spellId)&&m_spells[spellId]->State!=PLAYERSPELL_REMOVED;
 if (!(baseline&&owned)&&!AscensionFreePick::CanLearnSpell(this,spellId,temporary,owned))return;
 if (!m_spells.contains(spellId))m_spells[spellId]=new State;
 m_spells[spellId]->State=0;m_spells[spellId]->specMask=1;
 if (manager.info.at(spellId).passive)CastSpell(this,spellId,true);
 RESTORE
}
void select(Player& p,std::vector<unsigned> const& ranks,unsigned n){
 p.approved.clear();for (unsigned i=0;i<n;++i)p.approved.insert(ranks[i]);
 for (unsigned i=n;i<ranks.size();++i)p.removeSpell(ranks[i],255,false);
 for (unsigned i=0;i<n;++i)p.learnSpell(ranks[i]);
 AscensionFreePick::SynchronizeThreatCapstones(&p);
 AscensionFreePick::SynchronizeStewardTalentHelpers(&p);
}
void check(Player const& p,std::vector<unsigned> const& ranks,unsigned n){
 for (unsigned i=0;i<ranks.size();++i)assert(p.HasSpell(ranks[i])==(i<n));
 if (n)assert(p.HasAura(ranks[n-1]));else assert(p.auras.empty());
}
int main(){
 std::vector<unsigned> ranks={CATALOG};
 manager.next.clear();
 AscensionFreePick::TalentSpells={ranks.begin(),ranks.end()};
 AscensionFreePick::ClassSpells=AscensionFreePick::TalentSpells;
 for (unsigned i=0;i<ranks.size();++i){manager.info[ranks[i]]={ranks[i]};manager.next[ranks[i]]=i+1<ranks.size()?ranks[i+1]:0;}
 unsigned cases=0;
 for (unsigned n=1;n<=ranks.size();++n){
  Player fresh;select(fresh,ranks,n);check(fresh,ranks,n);
  assert(!AscensionFreePick::SynchronizeTalentRanks(&fresh));
  select(fresh,ranks,ranks.size());check(fresh,ranks,ranks.size());
  select(fresh,ranks,0);check(fresh,ranks,0);
  for (unsigned id:ranks)assert(fresh.m_spells.at(id)->State==PLAYERSPELL_REMOVED);
  select(fresh,ranks,n);check(fresh,ranks,n);
  for (unsigned i=n;i<ranks.size();++i)assert(!fresh.HasAura(ranks[i]));
  ++cases;
  Player saved;saved.approved={ranks.begin(),ranks.begin()+n};
  saved.inWorld=false;
  assert(!AscensionFreePick::SynchronizeTalentRanks(&saved));
  for (unsigned id:ranks)assert(!saved.HasSpell(id));
  saved.inWorld=true;
  assert(AscensionFreePick::SynchronizeTalentRanks(&saved));check(saved,ranks,n);
  saved.auras.clear();
  assert(AscensionFreePick::SynchronizeTalentRanks(&saved));check(saved,ranks,n);
  assert(!AscensionFreePick::SynchronizeTalentRanks(&saved));
  ++cases;
  Player stale;select(stale,ranks,ranks.size());stale.approved={ranks.begin(),ranks.begin()+n};
  AscensionFreePick::SynchronizeTalentRanks(&stale);check(stale,ranks,n);
  for (unsigned i=n;i<ranks.size();++i){assert(!stale.HasSpell(ranks[i]));assert(!stale.HasAura(ranks[i]));}
  for (unsigned id:ranks)stale.learnSpell(id);
  check(stale,ranks,n);assert(!AscensionFreePick::SynchronizeTalentRanks(&stale));
  ++cases;
 }
 Player missingKnown;missingKnown.approved={ranks[0]};missingKnown.auras={ranks.back()};
 assert(AscensionFreePick::SynchronizeTalentRanks(&missingKnown));check(missingKnown,ranks,1);
 assert(!missingKnown.HasAura(ranks.back()));
 Player empty;select(empty,ranks,ranks.size());empty.approved.clear();
 assert(AscensionFreePick::SynchronizeTalentRanks(&empty));check(empty,ranks,0);
 assert(!AscensionFreePick::SynchronizeTalentRanks(&empty));
 Player other;select(other,ranks,ranks.size());other.approved.clear();other.freepick=false;
 assert(!AscensionFreePick::SynchronizeTalentRanks(&other));
 assert(other.HasSpell(ranks.back())&&other.HasAura(ranks.back()));
 assert(AscensionFreePick::CanLearnSpell(&other,ranks.back(),false,true));
 AscensionMysticEnchant::SpellGrants={{900001,ranks.back()}};
 Player granted;granted.approved={ranks[0]};granted.activeGrants={900001};
 assert(AscensionFreePick::SynchronizeTalentRanks(&granted));
 assert(granted.HasSpell(ranks[0])&&granted.HasSpell(ranks.back())&&granted.HasAura(ranks.back()));
 assert(!granted.HasAura(ranks[0])&&(ranks.size()==2||!granted.HasAura(ranks[1])));
 assert(!AscensionFreePick::SynchronizeTalentRanks(&granted));
 assert(granted.HasSpell(ranks[0])&&granted.HasSpell(ranks.back()));
 assert(granted.HasAura(ranks.back())&&!granted.HasAura(ranks[0]));
 granted.auras.insert(ranks[0]);
 assert(AscensionFreePick::SynchronizeTalentRanks(&granted));
 assert(granted.HasSpell(ranks[0])&&granted.HasSpell(ranks.back()));
 assert(granted.HasAura(ranks.back())&&!granted.HasAura(ranks[0]));
 assert(!AscensionFreePick::SynchronizeTalentRanks(&granted));
 granted.activeGrants.clear();
 assert(AscensionFreePick::SynchronizeTalentRanks(&granted));check(granted,ranks,1);
 assert(!granted.HasAura(ranks.back()));
 Player unrelated;unrelated.m_spells[900002]=new State;unrelated.auras={900002};
 unrelated.approved={ranks[0]};
 assert(AscensionFreePick::SynchronizeTalentRanks(&unrelated));
 assert(unrelated.HasSpell(900002)&&unrelated.HasAura(900002));
 assert(!AscensionFreePick::SynchronizeTalentRanks(&unrelated));
 std::cout<<"PASS selected talent lifecycle core cases="<<cases+5<<std::endl;
 if (ranks[0]==47258){
  Player proc;select(proc,ranks,3);proc.auras.insert(54277);select(proc,ranks,1);AscensionFreePick::SynchronizeTalentRanks(&proc);assert(!proc.HasAura(54277));proc.auras.insert(54274);proc.approved.clear();AscensionFreePick::SynchronizeTalentRanks(&proc);assert(!proc.HasAura(54274));
  Player independent;independent.m_spells[54277]=new State;independent.auras.insert(54277);AscensionFreePick::SynchronizeTalentRanks(&independent);assert(independent.HasAura(54277));
 }

}
