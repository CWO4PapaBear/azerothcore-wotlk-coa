#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_ADD_PCT_MODIFIER=108,SPELLMOD_RANGE=5,SPELLMOD_DAMAGE=0,MAX_SPELLMOD=50;
constexpr int SPELL_AURA_MOD_POWER_REGEN_PERCENT=110,SPELL_AURA_MOD_POWER_REGEN=85,POWER_ENERGY=3,IN_MILLISECONDS=1000,UNIT_FIELD_POWER_REGEN_FLAT_MODIFIER=10,UNIT_FIELD_POWER_REGEN_INTERRUPTED_FLAT_MODIFIER=20;
using SpellModOp=int;using SpellModType=int;
#define LOG_DEBUG(...) ((void)0)
struct flag96{uint32 a,b,c;bool operator==(flag96 const&)const=default;};
struct Player{float multiplier=1,flat=0;std::array<float,32> stats{};Player* ToPlayer(){return this;}float GetTotalAuraMultiplierByMiscValue(int,int){return multiplier;}int GetTotalAuraModifierByMiscValue(int,int){return int(flat);}void SetStatFloatValue(int i,float v){stats[i]=v;}void UpdateEnergyRegen();};
int AsUnderlyingType(int x){return x;}
namespace AscensionFreePick{bool Applies(Player*){return true;}}
struct AuraEffect;
struct Base{uint32 stacks=1;Player owner;uint32 GetStackAmount()const{return stacks;}Player* GetUnitOwner(){return &owner;}template<class T>void CallScriptEffectCalcSpellModHandlers(AuraEffect*,T*){}};
struct SpellModifier{int op=0,type=0,value=0;uint32 spellId=0;flag96 mask{};explicit SpellModifier(Base*){}};
struct Effect{flag96 SpellClassMask;};struct Info{std::array<Effect,3> Effects;};
struct AuraEffect{
 uint32 id=0;int m_effIndex=0,aura=0,misc=0,amount=0;Base base;Info info;SpellModifier* m_spellmod=nullptr;
 ~AuraEffect(){delete m_spellmod;}uint32 GetId()const{return id;}int GetEffIndex()const{return m_effIndex;}int GetAuraType()const{return aura;}int GetMiscValue()const{return misc;}int GetAmount()const{return amount;}Base* GetBase(){return &base;}Info* GetSpellInfo(){return &info;}
 int scale(int amount){Player* caster=&base.owner;SCALING
 return amount;}void CalculateSpellMod();
};
CALCULATE
@REGEN@
struct Case{uint32 id,index,aura,operation;int amount;flag96 mask;};
int main(){
 std::array<Case, CASECOUNT> cases = {{CASES}};
 for(Case const& c:cases){
  for(uint32 n=1;n<=3;++n){
   AuraEffect a;a.id=c.id;a.m_effIndex=int(c.index);a.aura=int(c.aura);a.misc=int(c.operation);a.base.stacks=n;a.info.Effects[c.index].SpellClassMask=c.mask;
   a.amount=a.scale(c.amount);assert(a.amount==c.amount*int(n));a.CalculateSpellMod();
   if(c.aura==107||c.aura==108){assert(a.m_spellmod);assert(a.m_spellmod->value==c.amount*int(n));assert(a.m_spellmod->op==int(c.operation));assert(a.m_spellmod->mask==c.mask);a.amount=c.amount;a.CalculateSpellMod();assert(a.m_spellmod->value==c.amount);}
   else assert(!a.m_spellmod);
  }
 }
 for(int copies=0;copies<=3;++copies){Player p;p.multiplier=1.f+.06f*copies;p.UpdateEnergyRegen();assert(std::fabs(p.stats[13]+10.f-(10.f+.6f*copies))<.0001f);assert(p.stats[13]==p.stats[23]);}
}
