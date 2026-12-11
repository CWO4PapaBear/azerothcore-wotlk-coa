
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <vector>
using int32=int;using ObjectGuid=unsigned;
constexpr unsigned PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,PROC_EX_CRITICAL_HIT=2,SPELLVALUE_BASE_POINT0=0,SPELLVALUE_FORCED_CRIT_RESULT=1,TRIGGERED_FULL_MASK=1;constexpr float NOMINAL_MELEE_RANGE=5;
struct AuraEffect{};struct SpellInfo{};struct CustomSpellValues{int damage=0,crit=0;void AddSpellMod(unsigned id,int n){if(!id)damage=n;else crit=n;}};
struct Unit{bool area=true,hostile=true,los=true;unsigned id=0;Unit*pet=nullptr;std::vector<unsigned>casts;int amount=0,crit=0;Unit*ToPlayer(){return this;}Unit*GetGuardianPet(){return pet;}bool IsValidAttackTarget(Unit*u){return u->hostile;}bool IsWithinLOSInMap(Unit*u){return u->los;}unsigned GetGUID(){return id;}void CastCustomSpell(unsigned id,CustomSpellValues const&v,Unit*u,int,void*,AuraEffect const*){assert(id==954584);casts.push_back(u->id);amount=v.damage;crit=v.crit;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
std::list<Unit*>world;std::map<unsigned,Unit*>objects;
namespace Acore{struct AnyUnfriendlyNoTotemUnitInObjectRangeCheck{AnyUnfriendlyNoTotemUnitInObjectRangeCheck(Unit*,Unit*,float){}};template<class T>struct UnitListSearcher{std::list<Unit*>&out;UnitListSearcher(Unit*,std::list<Unit*>&o,T&):out(o){}};namespace Containers{void RandomResize(std::list<Unit*>&v,unsigned n){while(v.size()>n)v.pop_back();}}}
namespace Cell{template<class T>void VisitObjects(Unit*,T&s,float){s.out=world;}}
namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned id){return objects.contains(id)?objects[id]:nullptr;}}
struct DamageInfo{unsigned damage=100,raw=150;SpellInfo*spell=nullptr;Unit*victim=nullptr;unsigned GetDamage(){return damage;}unsigned GetUnmitigatedDamage(){return raw;}SpellInfo*GetSpellInfo(){return spell;}Unit*GetVictim(){return victim;}};
struct ProcEventInfo{Unit*actor;DamageInfo*hit;unsigned flags=4,crit=0;Unit*GetActor(){return actor;}DamageInfo*GetDamageInfo(){return hit;}unsigned GetTypeMask(){return flags;}unsigned GetHitMask(){return crit;}};
struct Probe{Unit*caster;Unit*target;unsigned prevented=0;Unit*GetCaster(){return caster;}Unit*GetTarget(){return target;}void PreventDefaultAction(){++prevented;}
@LOAD@
@PROC@
};
int main(){Unit owner,pet,victim;owner.pet=&pet;Probe probe{&owner,&pet};assert(probe.Load());owner.area=false;assert(!probe.Load());owner.area=true;probe.caster=nullptr;assert(!probe.Load());probe.caster=&owner;
std::vector<Unit>enemies(8);for(unsigned i=0;i<enemies.size();++i){enemies[i].id=i+1;world.push_back(&enemies[i]);objects[i+1]=&enemies[i];}enemies[0].hostile=false;enemies[1].los=false;world.push_front(&victim);DamageInfo hit;hit.victim=&victim;ProcEventInfo event{&pet,&hit};AuraEffect effect;probe.Cleave(&effect,event);assert(pet.casts.size()==5&&pet.amount==150&&pet.crit==0);for(auto id:pet.casts)assert(id>=3);pet.casts.clear();event.crit=2;probe.Cleave(&effect,event);assert(pet.casts.size()==5&&pet.crit==2);pet.casts.clear();hit.damage=0;probe.Cleave(&effect,event);hit.damage=100;SpellInfo info;hit.spell=&info;probe.Cleave(&effect,event);hit.spell=nullptr;event.flags=16;probe.Cleave(&effect,event);event.flags=4;event.actor=&owner;probe.Cleave(&effect,event);event.actor=&pet;owner.pet=nullptr;probe.Cleave(&effect,event);owner.pet=&pet;probe.caster=nullptr;probe.Cleave(&effect,event);probe.caster=&owner;event.hit=nullptr;probe.Cleave(&effect,event);assert(pet.casts.empty());
}
