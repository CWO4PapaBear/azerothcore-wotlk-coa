#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;using uint64=std::uint64_t;using uint8=std::uint8_t;using int32=std::int32_t;using AuraEffectHandleModes=int;
constexpr unsigned EFFECT_0=0,SPELL_PALADIN_AURA_MASTERY_IMMUNE=64364,SPELL_PALADIN_CONCENTRACTION_AURA=19746;
constexpr unsigned SPELL_ATTR7_NO_TARGET_DURATION_MOD=1,MECHANIC_ENRAGED=31,MECHANIC_SNARE=11,MECHANIC_DISORIENTED=2,MECHANIC_POLYMORPH=17,SPELL_AURA_MECHANIC_DURATION_MOD=117,SPELL_AURA_MECHANIC_DURATION_MOD_NOT_STACK=232,SPELL_AURA_MOD_AURA_DURATION_BY_DISPEL=245,SPELL_AURA_MOD_AURA_DURATION_BY_DISPEL_NOT_STACK=246,SPELLFAMILY_DRUID=7,SPELLFAMILY_PALADIN=10,MINUTE=60,IN_MILLISECONDS=1000;
template<class T,class U>void AddPct(T&v,U p){v+=v*p/100;}
struct SpellInfo{unsigned Id=0,SpellFamilyName=10,SpellIconID=0,Dispel=0;std::array<unsigned,3>SpellFamilyFlags{};uint64 mechanics=0;bool noMod=false;bool HasAttribute(unsigned)const{return noMod;}uint64 GetSpellMechanicMaskByEffectMask(unsigned)const{return mechanics;}};
struct AuraEffect{unsigned misc=0;int amount=-50;SpellInfo info;int GetMiscValue()const{return misc;}int GetAmount()const{return amount;}SpellInfo const*GetSpellInfo()const{return &info;}bool IsAffectedOnSpell(SpellInfo const*s)const{return s->SpellFamilyName==10&&bool(s->SpellFamilyFlags[0]&67240008);}};
struct Aura{unsigned caster=7;int duration=6000,max=6000;SpellInfo info;unsigned GetCasterGUID()const{return caster;}SpellInfo const*GetSpellInfo()const{return &info;}int GetDuration()const{return duration;}int GetMaxDuration()const{return max;}void SetDuration(int n){duration=n;}void SetMaxDuration(int n){max=n;}};
struct Application{Aura*aura;Aura*GetBase()const{return aura;}Application const*operator->()const{return this;}};
struct Unit;using Player=Unit;
struct Unit{unsigned guid=7;bool realm=true;int stronger=0;std::map<std::pair<unsigned,unsigned>,Aura>auras;std::map<unsigned,Application>applied;AuraEffect mastery,control;std::vector<AuraEffect const*>empty;Unit*ToPlayer(){return this;}Unit const*ToPlayer()const{return this;}bool InArena()const{return false;}bool MatchesSpellInteraction(unsigned,unsigned)const{return false;}unsigned GetGUID()const{return guid;}bool HasAura(unsigned id,unsigned owner=0)const{for(auto const&[k,v]:auras)if(k.first==id&&(!owner||k.second==owner))return true;return false;}Aura*GetAura(unsigned id,unsigned owner){auto it=auras.find({id,owner});return it==auras.end()?nullptr:&it->second;}void CastSpell(Unit*,unsigned id,bool){auras[{id,guid}].info.Id=id;}void RemoveOwnedAura(unsigned id,unsigned owner){auras.erase({id,owner});}AuraEffect*GetAuraEffect(unsigned id,unsigned,unsigned owner=0)const{if(!HasAura(id,owner))return nullptr;return const_cast<AuraEffect*>(id==31821?&mastery:id==831821?&control:nullptr);}auto const&GetAppliedAuras()const{return applied;}auto const&GetAuraEffectsByType(unsigned)const{return empty;}int GetTotalAuraModifierByMiscValue(unsigned,unsigned)const{return 0;}int GetMaxNegativeAuraModifierByMiscValue(unsigned type,unsigned misc)const{if(type!=232)return 0;int result=stronger;if(HasAura(831821,guid)&&(misc==2||misc==5||misc==14))result=std::min(result,-50);return result;}int ModSpellDuration(SpellInfo const*,Unit const*,int,bool,unsigned);};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->realm;}}
struct Base{Unit*owner;Aura parent{};Unit*GetTarget()const{return owner;}Unit*GetCaster()const{return owner;}unsigned GetCasterGUID()const{return owner->guid;}Aura*GetAura(){return &parent;}};
struct Active:Base{@ACTIVE@};struct Immune:Base{@IMMUNE@};
@DURATION@
int main(){Unit owner,target,caster;Active active{{&owner}};Immune immune{{&owner}};AuraEffect effect;owner.auras[{31821,7}].info.Id=31821;
for(int remaining:{6000,1000,1}){active.parent.duration=remaining;active.HandleEffectApply(&effect,0);auto*a=owner.GetAura(831821,7);assert(a&&a->duration==remaining&&a->max==6000);assert(owner.HasAura(64364,7));}
Aura own,foreign,blessing;own.caster=7;own.info.SpellFamilyFlags[0]=67108864;foreign=own;foreign.caster=99;blessing=own;blessing.info.SpellFamilyFlags[0]=65536;
target.applied={{1,{&foreign}},{2,{&blessing}}};assert(!immune.CheckAreaTarget(&target));target.applied[3]={&own};assert(immune.CheckAreaTarget(&target));own.info.SpellFamilyFlags[0]=64;assert(immune.CheckAreaTarget(&target));
SpellInfo control;control.SpellFamilyName=0;
for(unsigned mechanic:{2u,5u,14u,17u,12u,30u}){control.mechanics=1ULL<<mechanic;int expected=mechanic==2||mechanic==5||mechanic==14||mechanic==17?5000:10000;assert(caster.ModSpellDuration(&control,&owner,10000,false,7)==expected);assert(caster.ModSpellDuration(&control,&owner,10000,true,7)==10000);assert(caster.ModSpellDuration(&control,&owner,-1,false,7)==-1);control.noMod=true;assert(caster.ModSpellDuration(&control,&owner,10000,false,7)==10000);control.noMod=false;}
control.mechanics=1ULL<<17;owner.stronger=-70;assert(caster.ModSpellDuration(&control,&owner,10000,false,7)==3000);owner.stronger=0;owner.auras[{831821,99}].info.Id=831821;active.HandleEffectRemove(&effect,0);assert(!owner.HasAura(831821,7)&&owner.HasAura(831821,99));assert(caster.ModSpellDuration(&control,&owner,10000,false,7)==10000);
owner.realm=false;owner.auras.clear();active.HandleEffectApply(&effect,0);assert(owner.HasAura(64364,7)&&!owner.HasAura(831821,7));target.auras.clear();assert(!immune.CheckAreaTarget(&target));target.auras[{19746,7}]={};assert(immune.CheckAreaTarget(&target));
}
