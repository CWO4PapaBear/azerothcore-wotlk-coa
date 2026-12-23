
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <list>
#include <map>
#include <vector>
using uint32=unsigned;using uint8=unsigned char;using SpellEffIndex=int;
@ENUMS@
#define ASSERT assert
constexpr int SPELL_AURA_MOD_MAX_AFFECTED_TARGETS=0,SPELLMOD_MAX_TARGETS=0,EFFECT_0=0;
struct SpellImplicitTargetInfo
{
 struct StaticData{SpellTargetObjectTypes ObjectType;SpellTargetReferenceTypes ReferenceType;SpellTargetSelectionCategories Category;SpellTargetCheckTypes SelectionCheckType;SpellTargetDirectionTypes Direction;};static std::array<StaticData,TOTAL_SPELL_TARGETS>_data;Targets _target;explicit SpellImplicitTargetInfo(unsigned t=0):_target(Targets(t)){}Targets GetTarget()const{return _target;}SpellTargetReferenceTypes GetReferenceType()const;SpellTargetObjectTypes GetObjectType()const;SpellTargetCheckTypes GetCheckType()const;
};std::array<SpellImplicitTargetInfo::StaticData,TOTAL_SPELL_TARGETS>SpellImplicitTargetInfo::_data{};
struct Position{float x=0;};struct GameObject{};struct Unit:Position{unsigned guid=0;bool enemy=true;Unit*ToUnit(){return this;}GameObject*ToGameObject(){return nullptr;}unsigned GetGUID(){return guid;}Unit*ToPlayer(){return this;}Unit*GetSpellModOwner(){return this;}float GetLeewayBonusRadius(){return 0;}int GetTotalAuraModifierByAffectMask(int,void const*){return 0;}void ApplySpellMod(unsigned,int,unsigned&,void*){}};using WorldObject=Unit;using Player=Unit;
std::vector<Unit*>world;namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned id){for (auto*u:world)if (u->guid==id)return u;return nullptr;}}
struct SpellInfo{unsigned Id=0;struct Effect{SpellImplicitTargetInfo TargetA,TargetB;void*ImplicitTargetConditions=nullptr;float CalcRadius(Unit*)const{return 10;}}Effects[3];};
namespace Area52Shadowseer{bool MetadataEnabled=true;void Apply(SpellInfo*info){(void)info;@GUARD@
@BRANCH@}}
namespace AscensionFreePick{bool Applies(Unit*){return true;}}
namespace ClassDevice{void RemoveIgnored(Unit*,std::list<WorldObject*>&){}}
namespace Acore{enum class WorldObjectSpellAreaTargetSearchReason{Area};namespace Containers{void RandomResize(std::list<WorldObject*>&list,unsigned max){while (list.size()>max)list.pop_back();}}}
struct TargetsData{Unit*target;Position*GetSrcPos(){static Position source;return &source;}Position*GetDstPos(){return target;}Unit*GetUnitTarget(){return target;}};
Unit*DeadExplicitCorpseEffectTarget(SpellInfo*,TargetsData&,int){return nullptr;}
struct TargetInfo{unsigned targetGUID,effectMask;};struct SpellValue{unsigned MaxAffectedTargets=10;float RadiusMod=1;};
struct Spell
{
 Unit*m_caster;SpellInfo*m_spellInfo;TargetsData m_targets;SpellValue*m_spellValue;std::list<TargetInfo>m_UniqueTargetInfo;unsigned m_originalTargetGUID=0;
 void SearchAreaTargets(std::list<WorldObject*>&out,float radius,Position const*center,Unit*,SpellTargetObjectTypes,SpellTargetCheckTypes,void*,Acore::WorldObjectSpellAreaTargetSearchReason,SpellTargetReferenceTypes){for (auto*u:world)if (u->enemy&&std::abs(u->x-center->x)<=radius)out.push_back(u);}
 void CallScriptObjectAreaTargetSelectHandlers(std::list<WorldObject*>&,int,SpellImplicitTargetInfo const&){}
 void AddUnitTarget(Unit*u,unsigned mask,bool){for (auto&t:m_UniqueTargetInfo)if (t.targetGUID==u->guid){t.effectMask|=mask;return;}m_UniqueTargetInfo.push_back({u->guid,mask});}void AddGOTarget(GameObject*,unsigned){assert(false);}void SelectImplicitAreaTargets(int,SpellImplicitTargetInfo const&,unsigned);
};
@METHODS@
void Run(unsigned id,unsigned a,unsigned b,unsigned cap)
{
 for (bool enabled:{false,true})for (unsigned count:{0u,1u,9u,10u,11u,20u})
 {
  Unit caster,primary,outside,friendly;caster.x=0;caster.guid=1;primary.x=30;primary.guid=2;outside.x=41;outside.guid=3;friendly.x=30;friendly.guid=4;friendly.enemy=false;std::vector<Unit>nearby(count);world.clear();for (unsigned i=0;i<count;++i){nearby[i].x=30.1f+.1f*i;nearby[i].guid=10+i;world.push_back(&nearby[i]);}world.push_back(&primary);world.push_back(&outside);world.push_back(&friendly);
  Area52Shadowseer::MetadataEnabled=enabled;SpellInfo info;info.Id=id;info.Effects[0].TargetA=SpellImplicitTargetInfo(a);info.Effects[0].TargetB=SpellImplicitTargetInfo(b);Area52Shadowseer::Apply(&info);SpellValue value;value.MaxAffectedTargets=cap;Spell spell{&caster,&info,{&primary},&value,{}};
  if (info.Effects[0].TargetA.GetObjectType()==TARGET_OBJECT_TYPE_UNIT)spell.AddUnitTarget(&primary,1,true);
  spell.SelectImplicitAreaTargets(0,info.Effects[0].TargetB,1);assert(spell.m_UniqueTargetInfo.size()==std::min<unsigned>(count+1,enabled?10:11));for (auto const&t:spell.m_UniqueTargetInfo)assert(t.targetGUID!=outside.guid&&t.targetGUID!=friendly.guid&&t.targetGUID!=caster.guid);
 }
}
int main(){@SETUP@ @CASES@}
