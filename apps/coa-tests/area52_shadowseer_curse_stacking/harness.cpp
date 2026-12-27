#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <initializer_list>
#include <map>
#include <set>
#include <unordered_set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using int8=std::int8_t;using AuraType=unsigned;using SpellGroup=unsigned;using DamageEffectType=unsigned;
@ENUMS@
@CONSTANTS@
constexpr unsigned DISPEL_ENRAGE=9,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,DIRECT_DAMAGE=0,SPELL_DIRECT_DAMAGE=1,DOT=2;
unsigned errors=0;
#define LOG_ERROR(...) (++errors)
#define LOG_WARN(...) ((void)0)
#define LOG_INFO(...) Log(__VA_ARGS__)
template<class...T>void Log(T const&...){}
unsigned getMSTime(){return 0;}unsigned GetMSTimeDiffToNow(unsigned){return 0;}
template<class T,class U>void AddPct(T&value,U amount){value+=value*amount/100;}
struct SpellEffectInfo{unsigned Effect=0,ApplyAuraName=0,MiscValue=0;int amount=0;bool IsAura()const{return Effect==6&&ApplyAuraName!=0;}bool IsAreaAuraEffect()const{return false;}};
struct SpellInfo{unsigned Dispel=0,Id=0,first=0,SpellFamilyName=0,AttributesEx3=0,school=32;std::array<unsigned,3>SpellFamilyFlags{};std::array<SpellEffectInfo,3>Effects;bool AscensionInheritsResolvedAmount=false,ignore=false;SpellInfo const*GetFirstRankSpell()const;SpellInfo const*GetNextRankSpell()const{return nullptr;}std::array<SpellEffectInfo,3>const&GetEffects()const{return Effects;}bool HasAura(unsigned type)const{for(auto const&effect:Effects)if(effect.IsAura()&&effect.ApplyAuraName==type)return true;return false;}unsigned GetSchoolMask()const{return school;}bool HasAttribute(unsigned)const{return ignore;}};
struct Field{int value;template<class T>T Get()const{return T(value);}};struct Result{std::vector<std::array<Field,2>>rows{{{{1101},{3}}}};unsigned index=0;Field*Fetch(){return rows.at(index).data();}bool NextRow(){return ++index<rows.size();}}result;
using QueryResult=Result*;struct Database{QueryResult Query(char const*){result.index=0;return result.rows.empty()?nullptr:&result;}}WorldDatabase;
using SpellSpellGroupMap=std::multimap<unsigned,SpellGroup>;using SpellSpellGroupMapBounds=std::pair<SpellSpellGroupMap::const_iterator,SpellSpellGroupMap::const_iterator>;using SpellGroupSpellMap=std::multimap<SpellGroup,int>;using SpellGroupSpellMapBounds=std::pair<SpellGroupSpellMap::const_iterator,SpellGroupSpellMap::const_iterator>;
struct SpellMgr{std::map<unsigned,SpellInfo>rows;SpellSpellGroupMap inverse;SpellGroupSpellMap mSpellGroupSpell;std::map<SpellGroup,SpellGroupStackRule>mSpellGroupStack;std::map<SpellGroup,std::unordered_set<unsigned>>mSpellSameEffectStack;SpellInfo const*AssertSpellInfo(unsigned id){return &rows.at(id);}SpellSpellGroupMapBounds GetSpellSpellGroupMapBounds(unsigned id)const{return inverse.equal_range(id);}SpellGroupSpellMapBounds GetSpellGroupSpellMapBounds(SpellGroup)const;void GetSetOfSpellsInSpellGroup(SpellGroup,std::set<unsigned>&)const;void GetSetOfSpellsInSpellGroup(SpellGroup,std::set<unsigned>&,std::set<SpellGroup>&)const;bool IsSpellMemberOfSpellGroup(unsigned,SpellGroup)const;bool IsEffectInSameEffectStackGroup(SpellInfo const*,uint8,SpellGroup)const;bool AddSameEffectStackRuleSpellGroups(SpellInfo const*,uint8,uint32,int32,std::map<SpellGroup,int32>&)const;void LoadSpellGroupStackRules();}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return first?&manager.rows.at(first):this;}
struct AuraEffect{SpellInfo const*info;unsigned index=1;int overrideAmount=999;unsigned GetId()const{return info->Id;}unsigned GetEffIndex()const{return index;}SpellInfo const*GetSpellInfo()const{return info;}int GetAmount()const{return overrideAmount==999?info->Effects[index].amount:overrideAmount;}int GetMiscValue()const{return info->Effects[index].MiscValue;}int GetMiscValueB()const{return 0;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList effects,empty;bool player=true;Unit const*ToPlayer()const{return player?this:nullptr;}Unit const*GetCharmerOrOwner()const{return nullptr;}bool HasAura(unsigned)const{return false;}bool IsCharmedOwnedByPlayerOrPlayer()const{return player;}AuraEffectList const&GetAuraEffectsByType(unsigned type)const{return type==87?effects:empty;}float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)>const&)const;uint32 DamageTaken(Unit*,SpellInfo const*,uint32,DamageEffectType)const;};
namespace Area52WrathPetEffects{bool IsOwnedArea52Pet(Unit const*){return false;}}
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->player;}}namespace Area52Bulwark{bool InsightEffect(unsigned,bool){assert(false);return false;}}
int Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*){assert(false);return 0;}
@NATIVE@
@CONSUMER@
template<class F>void ApplySpellFix(std::initializer_list<unsigned>ids,F fn){for(unsigned id:ids)fn(&manager.rows.at(id));}
int main(){@SETUP@ @GROUPS@ @CORRECTION@ manager.LoadSpellGroupStackRules();assert(!errors&&manager.mSpellSameEffectStack.at(1101)==std::unordered_set<unsigned>{87});manager.LoadSpellGroupStackRules();assert(!errors&&manager.mSpellGroupStack.size()==1);Unit target,caster;SpellInfo payload;for(unsigned curse:{1490u,11721u,11722u,27228u,47865u})for(auto const&[id,info]:manager.rows){AuraEffect own{&manager.rows.at(curse)},other{&info};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,33u,36u,126u})for(bool player:{false,true}){caster.player=player;payload.school=school;target.effects={&own,&other};unsigned percent=(school&126)?std::max(own.GetAmount(),other.GetAmount()):0;float factor=1+percent/100.f;assert(std::abs(target.GetTotalAuraMultiplier(87,[&](AuraEffect const*effect){return effect->GetMiscValue()&school;})-factor)<.00001f);assert(target.DamageTaken(&caster,&payload,1000,SPELL_DIRECT_DAMAGE)==unsigned(1000*factor));assert(target.DamageTaken(&caster,&payload,1000,DOT)==unsigned(1000*factor));target.effects={&own};assert(target.DamageTaken(&caster,&payload,1000,DOT)==unsigned(1000*(1+((school&126)?own.GetAmount():0)/100.f)));target.effects.clear();assert(target.DamageTaken(&caster,&payload,1000,DOT)==1000);}}
SpellInfo independent;independent.Id=9999;independent.Effects[1]={6,87,32,5};AuraEffect extra{&independent},own{&manager.rows.at(47865)};payload.school=32;target.effects={&own,&extra};assert(std::abs(target.GetTotalAuraMultiplier(87,[](AuraEffect const*){return true;})-1.155f)<.00001f);extra.overrideAmount=-90;independent.Effects[1].MiscValue=127;assert(std::abs(target.GetTotalAuraMultiplier(87,[](AuraEffect const*){return true;})-.11f)<.00001f);payload.AscensionInheritsResolvedAmount=true;assert(target.DamageTaken(&caster,&payload,1000,DOT)==1000);payload.AscensionInheritsResolvedAmount=false;assert(target.DamageTaken(&caster,nullptr,1000,DOT)==1000);assert(target.DamageTaken(&caster,&payload,1000,DIRECT_DAMAGE)==1000);result.rows.clear();manager.LoadSpellGroupStackRules();assert(manager.mSpellSameEffectStack.empty()&&manager.mSpellGroupStack.empty());result.rows={{{{1101},{99}}}};manager.LoadSpellGroupStackRules();assert(errors==1&&manager.mSpellSameEffectStack.empty());result.rows={{{{1101},{3}}}};errors=0;manager.LoadSpellGroupStackRules();assert(!errors&&manager.mSpellSameEffectStack.at(1101).contains(87));}
