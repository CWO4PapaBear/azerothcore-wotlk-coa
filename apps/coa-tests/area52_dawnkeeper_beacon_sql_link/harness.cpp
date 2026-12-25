#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <tuple>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using ObjectGuid=unsigned;
@ENUMS@
@LINKENUM@
constexpr unsigned IMMUNITY_ID=1,AURA_REMOVE_BY_DEATH=1;
namespace Area52MysticRealm{bool profile=true;bool UsesFreePickEngine(){return profile;}}
constexpr unsigned MAX_SPELL_EFFECTS=3,TOTAL_SPELL_EFFECTS=256,AURA_EFFECT_HANDLE_REAL=1,AURA_EFFECT_HANDLE_REAPPLY=2;
struct SpellImplicitTargetInfo{unsigned _target=0;SpellImplicitTargetInfo()=default;SpellImplicitTargetInfo(unsigned n):_target(n){}struct StaticData{SpellTargetObjectTypes ObjectType;SpellTargetReferenceTypes ReferenceType;SpellTargetSelectionCategories SelectionCategory;SpellTargetCheckTypes SelectionCheckType;SpellTargetDirectionTypes DirectionType;};static std::array<StaticData,TOTAL_SPELL_TARGETS>_data;unsigned GetTarget()const{return _target;}SpellTargetReferenceTypes GetReferenceType()const{return _data.at(_target).ReferenceType;}SpellTargetObjectTypes GetObjectType()const{return _data.at(_target).ObjectType;}SpellTargetCheckTypes GetCheckType()const{return _data.at(_target).SelectionCheckType;}uint32 GetExplicitTargetMask(bool&,bool&)const;};
struct SpellEffectInfo{unsigned Effect=0,TriggerSpell=0;SpellImplicitTargetInfo TargetA,TargetB;bool IsEffect()const{return Effect!=0;}struct StaticData{SpellEffectImplicitTargetTypes ImplicitTargetType;SpellTargetObjectTypes UsedTargetObjectType;};static std::array<StaticData,TOTAL_SPELL_EFFECTS>_data;SpellEffectImplicitTargetTypes GetImplicitTargetType()const;SpellTargetObjectTypes GetUsedTargetObjectType()const;uint32 GetMissingTargetMask(bool,bool,uint32)const;uint32 GetProvidedTargetMask()const;};
struct SpellInfo{unsigned Id=0,Targets=0,ExplicitTargetMask=0;bool channel=false;SpellEffectInfo Effects[3];float GetMaxRange(bool)const{return 60;}unsigned GetExplicitTargetMask()const{return ExplicitTargetMask;}bool IsChanneled()const{return channel;}void _InitializeExplicitTargetMask();bool NeedsExplicitUnitTarget()const;bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;};
@TABLES@
@FUNCTIONS@
uint32 SpellEffectInfo::GetProvidedTargetMask()const{return GetTargetFlagMask(TargetA.GetObjectType())|GetTargetFlagMask(TargetB.GetObjectType());}
struct Aura{int stacks=1;int GetStackAmount()const{return stacks;}void ModStackAmount(int n){stacks+=n;}};
struct AuraEffect;
struct Unit{unsigned guid=1,calls=0,lastCaster=0,adds=0,immunities=0;std::map<std::pair<unsigned,unsigned>,Aura>auras;unsigned GetGUID()const{return guid;}void RemoveAurasDueToSpell(unsigned id){for(auto i=auras.begin();i!=auras.end();)if(i->first.first==id)i=auras.erase(i);else++i;}void AddAura(unsigned id,Unit*t){++adds;t->auras[{id,guid}]={};}void ApplySpellImmune(unsigned,unsigned,unsigned,bool){++immunities;}void CastSpell(Unit*t,unsigned id,bool,void*,AuraEffect const*){++calls;lastCaster=guid;t->auras[{id,guid}]={};}void CastSpell(Unit*t,unsigned id,bool,void*,void*,unsigned){CastSpell(t,id,true,nullptr,nullptr);}void CastCustomSpell(Unit*t,unsigned id,int const*,void*,void*,bool,void*,AuraEffect const*e){CastSpell(t,id,true,nullptr,e);}void RemoveAura(unsigned id,unsigned caster,unsigned,unsigned){auras.erase({id,caster});}Aura*GetAura(unsigned id,unsigned caster){auto it=auras.find({id,caster});return it==auras.end()?nullptr:&it->second;}};
struct Manager{std::map<unsigned,SpellInfo>rows;std::map<int,std::vector<int>>links;std::vector<int>const*GetSpellLinked(int id){auto it=links.find(id);return it==links.end()?nullptr:&it->second;}unsigned GetSpellIdForDifficulty(unsigned n,Unit*){return n;}SpellInfo const*GetSpellInfo(unsigned n){auto i=rows.find(n);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
struct AuraApplication{Unit*target;unsigned remove=0;Unit*GetTarget()const{return target;}unsigned GetRemoveMode()const{return remove;}};
struct AuraEffect{SpellInfo const*m_spellInfo;unsigned m_effIndex=0;int m_amount=0;Unit*caster;Aura parent;int GetAmount()const{return m_amount;}unsigned GetEffIndex()const{return m_effIndex;}Unit*GetCaster()const{return caster;}unsigned GetCasterGUID()const{return caster?caster->guid:0;}Aura const*GetBase()const{return &parent;}void HandleAuraLinked(AuraApplication const*,uint8,bool)const;};
@LINKED@

struct RootLink{unsigned id=53563,stack=3;Unit*owner;unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return owner?owner->guid:0;}unsigned GetStackAmount()const{return stack;}void Specific(Unit*target,Unit*caster,bool apply,bool onReapply){unsigned removeMode=0;@SQLLINK@}};
int main(){@SETUP@
for(bool profile:{false,true}){Area52MysticRealm::profile=profile;Unit healer,beacon;healer.guid=7;beacon.guid=8;RootLink root{53563,3,&healer};manager.links[53563+SPELL_LINK_AURA]={53651,10060,-999};root.Specific(&beacon,&healer,true,false);assert(healer.adds==(profile?1u:2u));assert(bool(beacon.GetAura(53651,7))==!profile&&beacon.GetAura(10060,7)&&beacon.immunities==1);
AuraApplication app{&beacon};AuraEffect native{&manager.rows.at(53563),0,0,&healer,{}};native.HandleAuraLinked(&app,1,true);assert(beacon.GetAura(53651,8)&&beacon.calls==1);beacon.auras[{53651,99}]={5};if(profile)beacon.auras[{53651,7}]={5};root.Specific(&beacon,&healer,true,true);assert(beacon.GetAura(53651,7)->stacks==(profile?5:3));root.Specific(&beacon,&healer,false,false);assert(bool(beacon.GetAura(53651,7))==profile&&!beacon.GetAura(10060,7)&&beacon.GetAura(53651,8)&&beacon.GetAura(53651,99));native.HandleAuraLinked(&app,1,false);assert(!beacon.GetAura(53651,8)&&beacon.GetAura(53651,99));}
Area52MysticRealm::profile=true;Unit healer,target;healer.guid=7;target.guid=8;RootLink other{777,1,&healer};manager.links[777+SPELL_LINK_AURA]={53651};other.Specific(&target,&healer,true,false);assert(target.GetAura(53651,7));other.Specific(&target,&healer,false,false);assert(!target.GetAura(53651,7));
}
