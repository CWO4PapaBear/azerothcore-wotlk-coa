#include "AscensionMysticSpellGrants.h"
using namespace AscensionMysticEnchant;
using Slots=std::array<uint32,16>;
struct SpellInfo{uint32 SpellLevel=1;};struct Manager{std::map<uint32,SpellInfo> rows;std::map<uint32,uint32> next,first;SpellInfo const* GetSpellInfo(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return first.contains(id)?first[id]:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}}manager;auto* sSpellMgr=&manager;
struct Entry{};struct Catalog{std::map<uint32,Entry> BySpell;}Data;std::map<uint32,uint32> Connected{{986162,1}};
std::string Setting(Player const* p){return "core.freepick.mystic."+std::to_string(p->m_activeSpec);}
bool InvestmentMet(Player const* p,Entry const&,bool){return p->investment;}
@READ@
@ACTIVE@
@REQUIRE@
struct State{std::set<uint32>Applied{986162};}stateObject;
void SynchronizeGrantTail(Player* player){State* state=&stateObject;@LOOP@}
void equip(Player& p,bool active){p.UpdatePlayerSetting(Setting(&p),0,active?986162:0);SynchronizeGrantTail(&p);}
void originals(Player& p){for(uint32 id:{8921u,139u,5143u})p.learnSpell(id);}
void requireOriginals(Player& p){for(uint32 id:{8921u,139u,5143u})assert(p.HasSpell(id)&&!p.replacements[id]);}
int main(){Data.BySpell[986162]={};for(uint32 id:{986163u,986164u,986165u,8921u,139u,5143u,5144u})manager.rows[id]={};manager.next[5143]=5144;manager.first[5144]=5143;
 Player p;originals(p);equip(p,true);for(uint32 id:{986163u,986164u,986165u})assert(p.HasSpell(id));requireOriginals(p);assert(!HasIndependentGrant(&p,986163,986162));unsigned learned=p.learns;SynchronizeGrantTail(&p);assert(p.learns==learned);
 p.m_activeSpec=1;equip(p,false);for(uint32 id:{986163u,986164u,986165u})assert(!p.HasSpell(id));requireOriginals(p);p.m_activeSpec=0;SynchronizeGrantTail(&p);for(uint32 id:{986163u,986164u,986165u})assert(p.HasSpell(id));requireOriginals(p);
 p.removeSpell(139,SPEC_MASK_ALL,false);SynchronizeGrantTail(&p);assert(!p.HasSpell(986164)&&p.HasSpell(986163)&&p.HasSpell(986165));p.learnSpell(139);SynchronizeGrantTail(&p);assert(p.HasSpell(986164));p.removeSpell(5143,SPEC_MASK_ALL,false);p.learnSpell(5144);SynchronizeGrantTail(&p);assert(p.HasSpell(986165));
 p.investment=false;SynchronizeGrantTail(&p);for(uint32 id:{986163u,986164u,986165u})assert(!p.HasSpell(id));p.investment=true;SynchronizeGrantTail(&p);assert(p.HasSpell(986165));
 Player independent;originals(independent);independent.learnSpell(986163);assert(HasIndependentGrant(&independent,986163,986162));equip(independent,true);assert(HasIndependentGrant(&independent,986163,986162));equip(independent,false);assert(independent.HasSpell(986163)&&!independent.HasSpell(986164));independent.m_activeSpec=1;assert(independent.HasSpell(986163));requireOriginals(independent);
 Player shared;originals(shared);equip(shared,true);SetGrantedSpell(&shared,999999,986164,true);assert(HasIndependentGrant(&shared,986164,986162));equip(shared,false);assert(shared.HasSpell(986164)&&!shared.HasSpell(986163));SetGrantedSpell(&shared,999999,986164,false);assert(!shared.HasSpell(986164));requireOriginals(shared);
 Player offline;originals(offline);equip(offline,true);offline.m_spells.erase(986163);SynchronizeGrantTail(&offline);assert(offline.HasSpell(986163));offline.session.logout=true;equip(offline,false);assert(offline.HasSpell(986163));offline.session.logout=false;SynchronizeGrantTail(&offline);assert(!offline.HasSpell(986163));
}
