#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=uint32;using SpellGroup=uint32;
constexpr uint32 SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_AURA_MOD_POWER_REGEN_PERCENT=110,SPELL_AURA_MOD_POWER_REGEN=85,POWER_ENERGY=3,IN_MILLISECONDS=1000,UNIT_FIELD_POWER_REGEN_FLAT_MODIFIER=10,UNIT_FIELD_POWER_REGEN_INTERRUPTED_FLAT_MODIFIER=20,UNIT_FIELD_POWER1=0,RATE_POWER_ENERGY=0;
uint32 AsUnderlyingType(uint32 x){return x;}
struct SpellInfo{uint32 Id;};struct AuraEffect{SpellInfo info;int32 amount,misc;uint32 GetId()const{return info.Id;}int32 GetAmount()const{return amount;}int32 GetMiscValue()const{return misc;}uint32 GetEffIndex()const{return 0;}SpellInfo const* GetSpellInfo()const{return &info;}};
using AuraEffectList=std::vector<AuraEffect const*>;
struct Unit{AuraEffectList auras;bool area=true;bool HasAura(uint32 id)const{return std::any_of(auras.begin(),auras.end(),[id](auto* a){return a->GetId()==id;});}Unit* ToPlayer()const{return const_cast<Unit*>(this);}Unit* GetCharmerOrOwner()const{return nullptr;}AuraEffectList const& GetAuraEffectsByType(AuraType)const{return auras;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;float GetTotalAuraMultiplierByMiscValue(AuraType,int32)const;};
namespace AscensionFreePick{bool Applies(Unit const* u){return u&&u->area;}}
int32 Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){return 0;}
struct Manager{bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,uint32,uint32,int32,std::map<SpellGroup,int32>&){return false;}}manager;Manager* sSpellMgr=&manager;
template<class T,class U>T CalculatePct(T base,U pct){return T(base*static_cast<float>(pct)/100.f);}template<class T,class U>T AddPct(T& base,U pct){return base+=CalculatePct(base,pct);}
struct World{float getRate(int){return 1.f;}}world;World* sWorld=&world;
struct Player:Unit{std::array<float,32>stats{},m_powerFraction{};uint32 energy=50,m_regenTimer=1000,m_regenTimerCount=2000;int GetTotalAuraModifierByMiscValue(int,int){return 0;}void SetStatFloatValue(int i,float v){stats[i]=v;}float GetFloatValue(int i){return stats[i];}void SetPower(uint32,uint32 v,bool,bool){energy=v;}void UpdateUInt32Value(uint32,uint32 v){energy=v;}void UpdateEnergyRegen();void Tick(){uint32 power=POWER_ENERGY,curValue=energy,maxValue=100;float addvalue=0;@BRANCH@
@TAIL@
}};
@MULTIPLIER@
@BYMISC@
@UPDATE@
int main(){
 for(int stacks=0;stacks<=20;++stacks){
  for(int copies=0;copies<=3;++copies){
   Player p;AuraEffect distortion{{986166},-10*stacks,3},vitality{{931122},6*copies,3};p.auras={&distortion,&vitality};p.UpdateEnergyRegen();p.Tick();
   float expected=10.f*(1.f-.1f*stacks)*(1.f+.06f*copies);
   assert(std::fabs(p.stats[13]+10.f-expected)<.0001f);
   if(stacks>10) assert(p.energy<50);
   else if(stacks==10) assert(p.energy==50);
   else assert(p.energy>50);
   p.energy=0;p.m_powerFraction[POWER_ENERGY]=0;p.Tick();if(stacks>=10)assert(p.energy==0);else assert(p.energy>0);
   p.energy=100;p.m_powerFraction[POWER_ENERGY]=0;p.Tick();if(stacks>10)assert(p.energy<100);else assert(p.energy==100);  }
 }
 for(auto [id,amount]:std::array<std::pair<uint32,int32>,3>{{{31122,13},{31123,26},{61329,40}}}){
  Player p;AuraEffect talent{{id},amount,POWER_ENERGY};p.auras={&talent};p.UpdateEnergyRegen();assert(std::fabs(p.stats[13]-float(amount)/10.f)<.0001f);p.Tick();assert(p.energy==uint32(60+amount/10));
  p.auras.clear();p.UpdateEnergyRegen();assert(std::fabs(p.stats[13])<.0001f);
  talent.info.Id=31122;talent.amount=13;p.auras={&talent};p.UpdateEnergyRegen();assert(std::fabs(p.stats[13]-1.3f)<.0001f);
  for(int copies=0;copies<=3;++copies){AuraEffect enchant{{931122},6*copies,POWER_ENERGY};p.auras={&talent,&enchant};p.UpdateEnergyRegen();assert(std::fabs(p.stats[13]+10.f-11.3f*(1.f+.06f*copies))<.0001f);}
 }
 Player plain;AuraEffect unrelated{{1},-200,3};plain.auras={&unrelated};plain.UpdateEnergyRegen();plain.Tick();assert(plain.energy==40);
 Player other;other.area=false;AuraEffect distortion{{986166},-200,3};other.auras={&distortion};other.UpdateEnergyRegen();other.Tick();assert(other.energy==40);
}
