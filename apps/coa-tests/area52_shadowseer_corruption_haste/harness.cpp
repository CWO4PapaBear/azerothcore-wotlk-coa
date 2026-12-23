#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
struct flag96{uint32 a=0,b=0,c=0;explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const& o)const{return {a&o.a,b&o.b,c&o.c};}};
@ENUM@
enum{BASE_ATTACK=0,UNIT_MOD_CAST_SPEED=0,SPELLMOD_ACTIVATION_TIME=19,IN_MILLISECONDS=1000,SPELL_ATTR5_SPELL_HASTE_AFFECTS_PERIODIC=1,SPELL_ATTR5_EXTRA_INITIAL_PERIOD=2,ASCENSION_SPELL_WEAVER_FORM_PERIODIC_HASTE=999999};
struct SpellInfo{unsigned Id=0,SpellFamilyName=5,attributes=0;flag96 SpellFamilyFlags{2,0,0};struct Effect{int Amplitude=3000;};std::array<Effect,3>Effects;bool IsAffected(uint32,flag96 const&)const;bool HasAttribute(unsigned mask)const{return attributes&mask;}};
struct AuraEffect;struct Unit;using Player=Unit;using AuraEffectList=std::vector<AuraEffect const*>;
struct Unit{AuraEffectList haste;float speed=1;float m_modAttackSpeedPct[1]{.5};bool player=true;auto const&GetAuraEffectsByType(unsigned)const{return haste;}Player const*ToPlayer()const{return player?this:nullptr;}Player*GetSpellModOwner(){return player?this:nullptr;}bool HasAuraTypeWithAffectMask(AuraType,SpellInfo const*)const;bool HasDurationShorteningPeriodicHaste(SpellInfo const*)const;float GetPeriodicHasteMultiplier(SpellInfo const*)const;float GetFloatValue(unsigned)const{return speed;}void ApplySpellMod(unsigned,unsigned,int&){}bool IsTotem()const{return false;}};
namespace AscensionFreePick{bool Applies(Player const*p){return p;}}
namespace AscensionTaming{int DominationPeriod(Unit*,unsigned,unsigned,int n){return n;}}
struct Aura{int duration=18000,maximum=18000;void CallScriptEffectCalcPeriodicHandlers(AuraEffect*,bool&,int&){}int GetDuration()const{return duration;}int GetMaxDuration()const{return maximum;}bool IsPassive()const{return false;}void SetDuration(int n){duration=n;}};
struct AuraEffect{unsigned id=17812,m_effIndex=0,type=3;bool m_isPeriodic=false;int m_amplitude=0,m_periodicTimer=0;uint32 m_tickNumber=0;SpellInfo const*m_spellInfo=nullptr;Aura base;unsigned GetId()const{return id;}unsigned GetAuraType()const{return type;}Aura*GetBase(){return &base;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool IsAffectedOnSpell(SpellInfo const*spell)const{return spell&&spell->IsAffected(5,{2,0,0});}void CalculatePeriodic(Unit*,bool,bool);};
@FUNCTIONS@
int main(){std::map<unsigned,SpellInfo>spells;@SETUP@ Unit caster;AuraEffect talent;talent.type=SPELL_AURA_PERIODIC_HASTE;caster.haste={&talent};@TARGETS@
 for (unsigned id:{@CORRUPTION@})for (float speed:{1.f,1.f/1.2f,1.f/1.5f,.5f}){
  caster.speed=speed;AuraEffect effect;effect.id=id;effect.m_spellInfo=&spells.at(id);effect.type=SPELL_AURA_PERIODIC_DAMAGE;effect.CalculatePeriodic(&caster,true,false);int expected=int(3000*speed);assert(effect.m_isPeriodic&&effect.m_amplitude==expected&&effect.m_periodicTimer==expected);assert(caster.HasDurationShorteningPeriodicHaste(effect.m_spellInfo));
  effect.m_periodicTimer=333;effect.CalculatePeriodic(&caster,false,false);assert(effect.m_periodicTimer==333&&effect.m_tickNumber==0);
  effect.base.duration=12345;effect.CalculatePeriodic(&caster,false,true);assert(effect.m_tickNumber==12345u/expected&&effect.m_periodicTimer==12345%expected);
  caster.haste.clear();effect.CalculatePeriodic(&caster,true,false);assert(effect.m_amplitude==3000);assert(!caster.HasDurationShorteningPeriodicHaste(effect.m_spellInfo));
  effect.CalculatePeriodic(nullptr,true,false);assert(effect.m_amplitude==3000);caster.haste={&talent};
 }
}
