#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <tuple>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using ObjectGuid=unsigned;
@ENUMS@
constexpr unsigned MAX_SPELL_EFFECTS=3,TOTAL_SPELL_EFFECTS=256,AURA_EFFECT_HANDLE_REAL=1,AURA_EFFECT_HANDLE_REAPPLY=2;
struct SpellImplicitTargetInfo{unsigned _target=0;SpellImplicitTargetInfo()=default;SpellImplicitTargetInfo(unsigned n):_target(n){}struct StaticData{SpellTargetObjectTypes ObjectType;SpellTargetReferenceTypes ReferenceType;SpellTargetSelectionCategories SelectionCategory;SpellTargetCheckTypes SelectionCheckType;SpellTargetDirectionTypes DirectionType;};static std::array<StaticData,TOTAL_SPELL_TARGETS>_data;unsigned GetTarget()const{return _target;}SpellTargetReferenceTypes GetReferenceType()const{return _data.at(_target).ReferenceType;}SpellTargetObjectTypes GetObjectType()const{return _data.at(_target).ObjectType;}SpellTargetCheckTypes GetCheckType()const{return _data.at(_target).SelectionCheckType;}uint32 GetExplicitTargetMask(bool&,bool&)const;};
struct SpellEffectInfo{unsigned Effect=0,TriggerSpell=0;SpellImplicitTargetInfo TargetA,TargetB;bool IsEffect()const{return Effect!=0;}struct StaticData{SpellEffectImplicitTargetTypes ImplicitTargetType;SpellTargetObjectTypes UsedTargetObjectType;};static std::array<StaticData,TOTAL_SPELL_EFFECTS>_data;SpellEffectImplicitTargetTypes GetImplicitTargetType()const;SpellTargetObjectTypes GetUsedTargetObjectType()const;uint32 GetMissingTargetMask(bool,bool,uint32)const;uint32 GetProvidedTargetMask()const;};
struct SpellInfo{unsigned Id=0,Targets=0,ExplicitTargetMask=0;bool channel=false;SpellEffectInfo Effects[3];float GetMaxRange(bool)const{return 60;}unsigned GetExplicitTargetMask()const{return ExplicitTargetMask;}bool IsChanneled()const{return channel;}void _InitializeExplicitTargetMask();bool NeedsExplicitUnitTarget()const;bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;};
@TABLES@
@FUNCTIONS@
uint32 SpellEffectInfo::GetProvidedTargetMask()const{return GetTargetFlagMask(TargetA.GetObjectType())|GetTargetFlagMask(TargetB.GetObjectType());}
struct Aura{int stacks=1;int GetStackAmount()const{return stacks;}void ModStackAmount(int n){stacks+=n;}};
struct AuraEffect;
struct Unit{unsigned guid=1,calls=0,lastCaster=0;std::map<std::pair<unsigned,unsigned>,Aura>auras;unsigned GetGUID()const{return guid;}void CastSpell(Unit*t,unsigned id,bool,void*,AuraEffect const*){++calls;lastCaster=guid;t->auras[{id,guid}]={};}void CastCustomSpell(Unit*t,unsigned id,int const*,void*,void*,bool,void*,AuraEffect const*e){CastSpell(t,id,true,nullptr,e);}void RemoveAura(unsigned id,unsigned caster,unsigned,unsigned){auras.erase({id,caster});}Aura*GetAura(unsigned id,unsigned caster){auto it=auras.find({id,caster});return it==auras.end()?nullptr:&it->second;}};
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellIdForDifficulty(unsigned n,Unit*){return n;}SpellInfo const*GetSpellInfo(unsigned n){auto i=rows.find(n);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
struct AuraApplication{Unit*target;unsigned remove=0;Unit*GetTarget()const{return target;}unsigned GetRemoveMode()const{return remove;}};
struct AuraEffect{SpellInfo const*m_spellInfo;unsigned m_effIndex=0;int m_amount=0;Unit*caster;Aura parent;int GetAmount()const{return m_amount;}unsigned GetEffIndex()const{return m_effIndex;}Unit*GetCaster()const{return caster;}unsigned GetCasterGUID()const{return caster?caster->guid:0;}Aura const*GetBase()const{return &parent;}void HandleAuraLinked(AuraApplication const*,uint8,bool)const;};
@LINKED@
int main(){@SETUP@
auto&root=manager.rows.at(53563);auto&child=manager.rows.at(53651);assert(child.ExplicitTargetMask==0&&!child.NeedsToBeTriggeredByCaster(&root,0));Unit healer,beacon;healer.guid=7;beacon.guid=8;AuraApplication app{&beacon};AuraEffect effect{&root,0,0,&healer,{}};
effect.HandleAuraLinked(&app,1,true);assert(beacon.calls==1&&healer.calls==0&&beacon.GetAura(53651,8));beacon.auras[{53651,99}]={};effect.parent.stacks=3;effect.HandleAuraLinked(&app,2,true);assert(beacon.GetAura(53651,8)->stacks==3&&beacon.GetAura(53651,99)->stacks==1);effect.HandleAuraLinked(&app,1,false);assert(!beacon.GetAura(53651,8)&&beacon.GetAura(53651,99));effect.HandleAuraLinked(&app,1,false);assert(beacon.GetAura(53651,99));
child.ExplicitTargetMask=TARGET_FLAG_UNIT;assert(child.NeedsToBeTriggeredByCaster(&root,0));effect.HandleAuraLinked(&app,1,true);assert(healer.calls==1&&beacon.GetAura(53651,7));effect.HandleAuraLinked(&app,1,false);assert(!beacon.GetAura(53651,7)&&beacon.GetAura(53651,99));effect.caster=nullptr;effect.HandleAuraLinked(&app,1,true);assert(healer.calls==1);manager.rows.erase(53651);effect.HandleAuraLinked(&app,1,true);
}
