#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
#include "Area52WorldforgedRules.h"
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;
@CONSTANTS@
bool highRoll=false;int32 irand(int32 low,int32 high){return highRoll?high:low;}
struct SpellInfo;struct CreatureTemplate {unsigned expansion=0;};struct CreatureBaseStats {std::array<float,3> BaseDamage{1,1,1};};
struct Unit {unsigned level=80;unsigned GetLevel()const{return level;}unsigned GetComboPoints()const{return 0;}bool IsControlledByPlayer()const{return true;}float ApplyEffectModifiers(SpellInfo const*,unsigned,float value)const{return value;}Unit const* ToCreature()const{return this;}CreatureTemplate const* GetCreatureTemplate()const{static CreatureTemplate row;return &row;}unsigned getClass()const{return 10;}};
struct SpellEffectInfo {SpellInfo const* _spellInfo=nullptr;unsigned EffectIndex=0,Effect=0,ApplyAuraName=0,TriggerSpell=0;float RealPointsPerLevel=0,PointsPerComboPoint=0;int32 BasePoints=0,DieSides=0;int32 CalcValue(Unit const*,int32 const* = nullptr,Unit const* = nullptr)const;int32 CalcBaseValue(int32)const;};
struct SpellInfo {unsigned Id=0,MaxLevel=0,BaseLevel=0,SpellLevel=0;std::array<SpellEffectInfo,3> Effects{};bool HasAttribute(unsigned)const{return false;}};
namespace AscensionBattlegroundCombat {int32 RankCatchUpBasePoints(Unit const*,SpellInfo const*,unsigned,int32 n){return n;}}
struct Scripts {void ModifySpellEffectBaseValue(Unit const*,SpellInfo const*,unsigned,float&){} }scripts;auto* sScriptMgr=&scripts;
struct Manager {SpellInfo const* GetSpellInfo(unsigned){return nullptr;}}manager;auto* sSpellMgr=&manager;
struct Objects {CreatureBaseStats const* GetCreatureBaseStats(unsigned,unsigned){static CreatureBaseStats row;return &row;}}objects;auto* sObjectMgr=&objects;
@NATIVE@
int main()
{
 struct Row {unsigned id,max,base,level,index,type,aura;int32 amount,die;float per;};std::vector<Row> rows={@CASES@};assert(rows.size()>500);
 bool recoil=false,crash=false,wizard=false;
 for(auto const& row:rows)
 {
  SpellInfo info;info.Id=row.id;info.MaxLevel=row.max;info.BaseLevel=row.base;info.SpellLevel=row.level;auto& effect=info.Effects[row.index];effect._spellInfo=&info;effect.EffectIndex=row.index;effect.Effect=row.type;effect.ApplyAuraName=row.aura;effect.BasePoints=row.amount;effect.DieSides=row.die;effect.RealPointsPerLevel=row.per;
  for(unsigned level=1;level<=80;++level)for(bool high:{false,true})
  {
   highRoll=high;Unit caster;caster.level=level;int rolled=row.die==0?0:row.die==1?1:high?std::max(row.die,1):std::min(row.die,1);int capped=int(level);if (row.max&&level>row.max)capped=row.max;else if (level<row.base)capped=row.base;int delta=capped-int(std::max(row.base,row.level));int32 expected=row.amount+int32(float(delta)*row.per)+rolled;assert(effect.CalcValue(&caster)==expected);assert(effect.CalcValue(nullptr)==row.amount+rolled);
  }
  if (row.id==781300&&row.index==0){for(unsigned level=1;level<=80;++level)for(unsigned copies=1;copies<=3;++copies){Unit caster;caster.level=level;int32 desired=WorldforgedAmount(781300,level,copies);int32 override=effect.CalcBaseValue(desired);highRoll=false;assert(effect.CalcValue(&caster,&override)==desired);}wizard=true;}
  if (row.id==32409&&row.index==0){Unit caster;for(int value:{1,650,100000}){int32 override=effect.CalcBaseValue(value);highRoll=false;assert(effect.CalcValue(&caster,&override)==value);}recoil=true;}
  if (row.id==977714&&row.index==0){Unit caster;highRoll=false;caster.level=1;assert(effect.CalcValue(&caster)==2);caster.level=80;assert(effect.CalcValue(&caster)==2909);crash=true;}
 }
 assert(recoil&&crash&&wizard);
}
