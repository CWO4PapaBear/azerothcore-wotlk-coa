#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellSchoolMask=unsigned;
enum{SPELLMOD_THREAT=14,SPELL_AURA_MOD_THREAT=10,SPELL_SCHOOL_NORMAL=0,SPELL_SCHOOL_HOLY=1,SPELL_SCHOOL_FIRE=2,SPELL_SCHOOL_NATURE=3,SPELL_SCHOOL_FROST=4,SPELL_SCHOOL_SHADOW=5,SPELL_SCHOOL_ARCANE=6,MAX_SPELL_SCHOOL=7,SPELL_SCHOOL_MASK_NORMAL_ENUM=1,SPELL_SCHOOL_MASK_HOLY=2,SPELL_SCHOOL_MASK_FIRE=4,SPELL_SCHOOL_MASK_NATURE=8,SPELL_SCHOOL_MASK_FROST=16,SPELL_SCHOOL_MASK_SHADOW=32,SPELL_SCHOOL_MASK_ARCANE=64,RATE_THREAT_TANK_STANCE=0,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1};
constexpr unsigned SPELL_SCHOOL_MASK_NORMAL=1;
struct Unit;using Player=Unit;
struct SpellInfo{unsigned Id=686,school=32;unsigned GetSchoolMask()const{return school;}};
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};
struct AuraEffect{unsigned id=957339,mask=127;int amount=-20;unsigned GetId()const{return id;}unsigned GetMiscValue()const{return mask;}int GetAmount()const{return amount;}void HandleModThreat(AuraApplication const*,uint8,bool)const;};
struct ThreatManager{explicit ThreatManager(Unit* owner):_owner(owner){}Unit*_owner;float _singleSchoolModifiers[7]={1,1,1,1,1,1,1};mutable std::map<unsigned,float>_multiSchoolModifiers;bool _inTankStance=false;static float CalculateModifiedThreat(float,Unit const*,SpellInfo const*,uint32);void UpdateMySpellSchoolModifiers();};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;bool player=true,area=true;AuraEffectList effects;ThreatManager mgr{this};Unit const*ToPlayer()const{return player?this:nullptr;}bool IsPlayer()const{return player;}bool HasAura(unsigned id)const{for(auto*e:effects)if(e->id==id)return true;return false;}Player*GetSpellModOwner()const{return nullptr;}void ApplySpellMod(unsigned,unsigned,float&){}ThreatManager const&GetThreatMgr()const{return mgr;}ThreatManager&GetThreatMgr(){return mgr;}AuraEffectList const&GetAuraEffectsByType(unsigned)const{return effects;}template<class F>float GetTotalAuraMultiplier(unsigned,F const&filter)const{float result=1;for(auto*e:effects)if(filter(e))result*=1+e->amount/100.f;return result;}float GetTotalAuraMultiplierByMiscMask(unsigned type,unsigned mask)const{return GetTotalAuraMultiplier(type,[mask](AuraEffect const*e){return bool(e->mask&mask);});}int GetMaxPositiveAuraModifierByMiscMask(unsigned,unsigned)const{return 0;}};
struct SpellThreatEntry{float pctMod=1;};struct Manager{SpellThreatEntry const*GetSpellThreatEntry(unsigned){return nullptr;}}manager,*sSpellMgr=&manager;
struct World{float getRate(unsigned){return 1;}}world,*sWorld=&world;
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
namespace Ascension{bool IsTankStanceAura(unsigned){return false;}}
template<class T,class U>void AddPct(T&v,U percent){v+=v*percent/100;}
@FUNCTIONS@
bool close(float a,float b){return std::abs(a-b)<.001f;}
int main(){Unit p;AuraEffect cap;AuraApplication app{&p};SpellInfo spell;
 for(bool present:{false,true}){p.effects=present?Unit::AuraEffectList{&cap}:Unit::AuraEffectList{};cap.HandleModThreat(&app,1,true);for(unsigned mask:{1u,2u,4u,8u,16u,32u,64u,34u,127u}){spell.school=mask;for(float base:{0.f,1.f,100.f,1000.f})assert(close(ThreatManager::CalculateModifiedThreat(base,&p,&spell,0),base*(present?.8f:1.f)));}assert(close(ThreatManager::CalculateModifiedThreat(100,&p,nullptr,0),present?80:100));}
 AuraEffect independent{9999,32,10};p.effects={&cap,&independent};cap.HandleModThreat(&app,1,true);spell.school=32;assert(close(ThreatManager::CalculateModifiedThreat(100,&p,&spell,0),88));spell.school=34;assert(close(ThreatManager::CalculateModifiedThreat(100,&p,&spell,0),88));p.effects={&independent};cap.HandleModThreat(&app,1,false);assert(close(ThreatManager::CalculateModifiedThreat(100,&p,&spell,0),110));assert(p.mgr._multiSchoolModifiers.contains(34));cap.HandleModThreat(&app,0,true);assert(p.mgr._multiSchoolModifiers.contains(34));
 p.player=false;p.effects={&cap};cap.HandleModThreat(&app,1,true);assert(close(ThreatManager::CalculateModifiedThreat(100,&p,&spell,0),80));
}
