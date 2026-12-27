#include <cassert>
#include <cstdint>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using SpellCastResult=int;
enum{EFFECT_0=0,SPELL_EFFECT_HEAL_PCT=136,HEAL=0,POWER_MANA=0,SPELL_PALADIN_FORBEARANCE=25771,SPELL_PALADIN_AVENGING_WRATH_MARKER=61987,SPELL_PALADIN_IMMUNE_SHIELD_MARKER=61988,SPELL_FAILED_TARGET_AURASTATE=1,SPELL_CAST_OK=0,SPELLVALUE_BASE_POINT1=1};
struct Unit{unsigned maximum=10000,mana=1000;bool alive=true;std::set<unsigned>auras;std::vector<unsigned>cast;unsigned GetMaxHealth(){return maximum;}bool IsAlive(){return alive;}bool HasAura(unsigned id){return auras.contains(id);}bool HasAuraOrTwin(unsigned id){return HasAura(id);}bool HasAnyAuras(unsigned a,unsigned b,unsigned c){return HasAura(a)||HasAura(b)||HasAura(c);}bool HasActivePowerType(unsigned){return true;}unsigned GetPower(unsigned){return mana;}unsigned CountPctFromMaxHealth(int n){return maximum*n/100;}template<class T>unsigned SpellHealingBonusDone(Unit*,T const*,unsigned n,unsigned,unsigned){return n*120/100;}template<class T>unsigned SpellHealingBonusTaken(Unit*,T const*,unsigned n,unsigned){return n*80/100;}void CastSpell(Unit*t,unsigned id,bool){cast.push_back(id);t->auras.insert(id);}void AddAura(unsigned id,Unit*t){CastSpell(t,id,true);}void CastCustomSpell(unsigned,unsigned,int,Unit*,bool){}};
struct SpellEffectInfo{unsigned Effect=136;int MiscValue=1,amount=100;int CalcValue(Unit*)const{return amount;}};
struct SpellInfo{unsigned Id=633;SpellEffectInfo Effects[3];};
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
struct Base{Unit*caster,*target;SpellInfo info;int hit=1;Unit*GetCaster(){return caster;}Unit*GetExplTargetUnit(){return target;}Unit*GetHitUnit(){return target;}SpellInfo*GetSpellInfo(){return &info;}int GetHitHeal(){return hit;}void SetHitHeal(unsigned n){hit=int(n);}};
struct Lay:Base{int _manaAmount=0;@LAY@};
struct Immunity:Base{@IMMUNE@};
int main(){
 for(auto const&[id,pct]:std::vector<std::pair<unsigned,int>>{@CASES@})for(bool self:{false,true}){Unit caster,target;target.maximum=50000;Lay lay;lay.caster=&caster;lay.target=self?&caster:&target;lay.info.Id=id;lay.info.Effects[0].amount=pct;assert(lay.CheckCast()==SPELL_CAST_OK);lay.HandleCasterHealthHeal();assert(lay.hit==int(caster.maximum*pct/100*120/100*80/100));lay.HandleScript();assert(lay.target->HasAura(25771)&&!lay.target->HasAura(61987)&&!lay.target->HasAura(61988));assert(lay.CheckCast()==SPELL_FAILED_TARGET_AURASTATE);}
 Unit caster,target;Lay lay;lay.caster=&caster;lay.target=&target;
 for(unsigned marker:{25771u,61987u,61988u}){target.auras={marker};assert(lay.CheckCast()==SPELL_FAILED_TARGET_AURASTATE);}target.auras.clear();target.alive=false;lay.hit=100;lay.HandleCasterHealthHeal();assert(lay.hit==100);target.alive=true;lay.hit=0;lay.HandleCasterHealthHeal();assert(lay.hit==0);lay.target=nullptr;lay.hit=100;lay.HandleCasterHealthHeal();assert(lay.hit==100);
 Immunity shield;shield.caster=&caster;shield.target=nullptr;assert(shield.CheckCast()==SPELL_CAST_OK);caster.auras.insert(25771);assert(shield.CheckCast()==SPELL_FAILED_TARGET_AURASTATE);caster.auras.clear();shield.target=&target;assert(shield.CheckCast()==SPELL_CAST_OK);shield.TriggerDebuffs();assert(target.auras==std::set<unsigned>({25771,61987,61988})&&caster.auras.empty());for(unsigned marker:{25771u,61987u}){target.auras={marker};assert(shield.CheckCast()==SPELL_FAILED_TARGET_AURASTATE);}shield.target=nullptr;unsigned count=caster.cast.size();shield.TriggerDebuffs();assert(caster.cast.size()==count);
}
