#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using AuraType=unsigned;using WeaponAttackType=unsigned;using SpellSpellGroupMap=std::multimap<unsigned,unsigned>;using SpellSpellGroupMapBounds=std::pair<SpellSpellGroupMap::const_iterator,SpellSpellGroupMap::const_iterator>;
enum{AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,UNIT_FIELD_BASEATTACKTIME=0,UNIT_MOD_CAST_SPEED=3,MAX_SPELL_SCHOOL=7,UNIT_FIELD_POWER_COST_MULTIPLIER=4,SPELL_GROUP_STACK_RULE_EXCLUSIVE_SAME_EFFECT=3};
unsigned AsUnderlyingType(unsigned value){return value;}void ApplyPercentModFloatVar(float&v,float amount,bool apply){if(apply)v*=1+amount/100;else v/=1+amount/100;}
template<class T,class U>float CalculatePct(T value,U percent){return value*percent/100.f;}
struct SpellInfo{unsigned Id=0,castIndex=0;int amount=0;std::array<unsigned,3>types{};SpellInfo const*GetFirstRankSpell()const{return this;}};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellSpellGroupMap groups={{2825,1122},{32182,1122},{12472,1122},{10060,1122}};auto GetSpellSpellGroupMapBounds(unsigned id)const{return groups.equal_range(id);}unsigned GetSpellGroupStackRule(unsigned id)const{return id==1122?3:0;}bool IsEffectInSameEffectStackGroup(SpellInfo const*info,unsigned i,unsigned group)const{auto bounds=groups.equal_range(info->Id);return bounds.first!=bounds.second&&group==1122&&(info->types[i]==65||info->types[i]==192);}}manager,*sSpellMgr=&manager;
struct Unit;using Player=Unit;
struct AuraEffect{SpellInfo const*info;int amount;unsigned index=0,type=65,misc=126;unsigned GetId()const{return info?info->Id:0;}int GetAmount()const{return amount;}unsigned GetEffIndex()const{return index;}unsigned GetAuraType()const{return type;}int GetMiscValue()const{return misc;}SpellInfo const*GetSpellInfo()const{return info;}void HandleModCastingSpeed(struct AuraApplication const*,uint8,bool)const;void HandleModMeleeRangedSpeedPct(struct AuraApplication const*,uint8,bool)const;void HandleModPowerCostPCT(struct AuraApplication const*,uint8,bool)const;};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;mutable AuraEffectList filtered;float fields[11]={2000,2000,2000,1,0,0,0,0,0,0,0};float m_modAttackSpeedPct[3]={1,1,1};unsigned m_attackTimer[3]={1000,1000,1000};bool instant=false;
 Unit*ToPlayer(){return this;}void SetInstantCast(bool value){instant=value;}float GetFloatValue(unsigned index)const{return fields[index];}void SetFloatValue(unsigned i,float value){fields[i]=value;}unsigned GetAttackTime(unsigned)const{return 2000;}void ApplyModSignedFloatValue(unsigned i,float amount,bool apply){fields[i]+=apply?amount:-amount;}
 AuraEffectList const&GetAuraEffectsByType(unsigned type)const{filtered.clear();for(auto*a:auras)if(a->type==type)filtered.push_back(a);return filtered;}
 int32 GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,AuraType,bool=false,int32=0)const;void ApplyCastTimePercentMod(float,bool);void ApplyAttackTimePercentMod(WeaponAttackType,float,bool);
};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
namespace AscensionFreePick{bool Applies(Unit*){return true;}}
@FUNCTIONS@
bool close(float a,float b){return std::abs(a-b)<.001f;}
void Cost(unsigned id,int amount){SpellInfo info;info.Id=id;AuraEffect cost{&info,amount,0,72,126};Unit u;AuraApplication app{&u};cost.HandleModPowerCostPCT(&app,0,true);for(unsigned s=0;s<7;++s)assert(u.fields[4+s]==0);cost.HandleModPowerCostPCT(&app,1,true);for(unsigned s=0;s<7;++s)assert(close(u.fields[4+s],s?amount/100.f:0));u.fields[4+5]-=.1f;cost.HandleModPowerCostPCT(&app,1,false);for(unsigned s=0;s<7;++s)assert(close(u.fields[4+s],s==5?-.1f:0));}
int main(){@SETUP@
 for(unsigned id:{2825u,32182u,10060u,12472u}){auto const&info=manager.rows.at(id);Unit u;AuraApplication app{&u};AuraEffect speed{&info,info.amount,info.castIndex};u.auras={&speed};speed.HandleModCastingSpeed(&app,1,true);assert(close(u.fields[3],1.f/(1+info.amount/100.f)));speed.HandleModCastingSpeed(&app,1,false);assert(close(u.fields[3],1));speed.HandleModCastingSpeed(&app,0,true);assert(close(u.fields[3],1));}
 auto const&info=manager.rows.at(2825);Unit u;AuraApplication app{&u};AuraEffect low{&info,20},high{&manager.rows.at(32182),30,manager.rows.at(32182).castIndex};u.auras={&low};low.HandleModCastingSpeed(&app,1,true);u.auras.push_back(&high);high.HandleModCastingSpeed(&app,1,true);assert(close(u.fields[3],1.f/1.3f));high.HandleModCastingSpeed(&app,1,false);u.auras={&low};assert(close(u.fields[3],1.f/1.2f));low.HandleModCastingSpeed(&app,1,false);assert(close(u.fields[3],1));u.auras={&high};high.HandleModCastingSpeed(&app,1,true);u.auras.push_back(&low);low.HandleModCastingSpeed(&app,1,true);assert(close(u.fields[3],1.f/1.3f));low.HandleModCastingSpeed(&app,1,false);u.auras={&high};high.HandleModCastingSpeed(&app,1,false);u.auras.clear();assert(close(u.fields[3],1));
 AuraEffect attack{&info,30,2,192};u.auras={&attack};attack.HandleModMeleeRangedSpeedPct(&app,1,true);for(unsigned i=0;i<3;++i){assert(close(u.fields[i],2000.f/1.3f));assert(close(u.m_modAttackSpeedPct[i],1.f/1.3f));assert(std::abs(int(u.m_attackTimer[i])-769)<=1);}attack.HandleModMeleeRangedSpeedPct(&app,1,false);for(unsigned i=0;i<3;++i){assert(close(u.fields[i],2000));assert(close(u.m_modAttackSpeedPct[i],1));assert(std::abs(int(u.m_attackTimer[i])-1000)<=2);}attack.HandleModMeleeRangedSpeedPct(&app,0,true);assert(close(u.fields[0],2000));
 low.amount=1000;low.HandleModCastingSpeed(&app,1,true);assert(u.instant);low.HandleModCastingSpeed(&app,1,false);assert(!u.instant);
}
