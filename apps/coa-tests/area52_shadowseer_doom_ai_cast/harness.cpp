
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=unsigned;using int32=int;using TriggerCastFlags=unsigned;using SpellCastResult=int;
@FLAGS@
constexpr unsigned SMART_ACTION_CAST=11,SMART_TARGET_SELF=1,SMART_TARGET_VICTIM=2,POWER_MANA=0,CURRENT_CHANNELED_SPELL=0,UNIT_STATE_ROOT=1,UNIT_FIELD_FLAGS=0,UNIT_FLAG_SILENCED=1,SPELL_ATTR2_IGNORE_LINE_OF_SIGHT=1,TRIGGERED_FULL_MASK=0xffff,TRIGGERED_NONE=0;
constexpr float NOMINAL_MELEE_RANGE=5;constexpr int SPELL_CAST_OK=0,SPELL_FAILED_SPELL_IN_PROGRESS=1,SPELL_FAILED_OUT_OF_RANGE=2;
#define LOG_DEBUG(...) ((void)0)
#define CAST_AI(type,ai) ai
namespace VMAP{enum ModelIgnoreFlags{M2};}
struct Unit;struct SpellInfo{float min=0,max=30;int CalcPowerCost(Unit*,unsigned)const{return 0;}unsigned GetSchoolMask()const{return 32;}bool HasAttribute(unsigned)const{return false;}};
struct Manager{SpellInfo info;SpellInfo const*GetSpellInfo(unsigned){return &info;}}manager;auto*sSpellMgr=&manager;
struct Map{bool dungeon=false;bool IsDungeon(){return dungeon;}};
struct Unit
{
 Unit*victim=nullptr;int casts=0,moves=0,result=0;unsigned last=0;Unit*lastTarget=nullptr;float distance=5;bool los=true;Map map;
 Unit*ToUnit(){return this;}Unit*GetVictim(){return victim;}Unit*SummonTrigger(float,float,float,float,int){return nullptr;}float GetPositionX(){return 0;}float GetPositionY(){return 0;}float GetPositionZ(){return 0;}float GetOrientation(){return 0;}
 int CastSpell(Unit*t,unsigned id,unsigned=0){++casts;last=id;lastTarget=t;return result;}bool HasAura(unsigned){return false;}Unit&GetThreatMgr(){return *this;}unsigned GetThreatListSize(){return 2;}unsigned GetPower(unsigned){return 10000;}float GetPowerPct(unsigned){return 100;}void InterruptNonMeleeSpells(bool){}Map*GetMap(){return &map;}void*GetCurrentSpell(unsigned){return nullptr;}
 float GetDistance(Unit*t){return t==this?0:distance;}float GetSpellMaxRangeForTarget(Unit*,SpellInfo const*i){return i->max;}float GetSpellMinRangeForTarget(Unit*,SpellInfo const*i){return i->min;}float GetMeleeRange(Unit*){return 5;}bool IsWithinLOSInMap(Unit*,VMAP::ModelIgnoreFlags){return los;}bool HasUnitState(unsigned){return false;}bool HasFlag(unsigned,unsigned){return false;}bool IsVehicle(){return false;}bool IsRooted(){return false;}Unit*AI(){return this;}void DistanceYourself(float){++moves;}void SetCurrentRangeMode(bool,float){++moves;}void SetCombatMovement(bool,bool){++moves;}
};
using WorldObject=Unit;bool IsUnit(WorldObject*p){return p!=nullptr;}void CoABossProbeSmartCast(Unit*,unsigned,int,char const*){}
namespace Acore::Containers{void RandomResize(std::vector<WorldObject*>&v,unsigned n){if (v.size()>n)v.resize(n);}}
struct SmartScriptHolder{unsigned target=2;struct Action{struct Cast{unsigned spell=0,castFlags=0,triggerFlags=0,targetsLimit=0;}cast;}action;bool IsAreatriggerScript(){return false;}unsigned GetTargetType(){return target;}};
struct Script
{
 Unit*me;Unit*go=nullptr;int retries=0;void RetryLater(SmartScriptHolder&,bool){++retries;}
 std::vector<WorldObject*>Targets(SmartScriptHolder&e){std::vector<WorldObject*>targets;WorldObject*baseObject=me;switch (e.GetTargetType()){@TARGET@default:break;}return targets;}
 void Cast(SmartScriptHolder&e){auto targets=Targets(e);Unit*unit=nullptr;switch (11){@ACTION@default:break;}}
};
void Run(unsigned spell,unsigned target,float min,float max)
{
 Unit caster,victim;caster.victim=&victim;caster.distance=std::max(min,std::min(max,10.f));manager.info={min,max};Script script{&caster};SmartScriptHolder e;e.target=target;e.action.cast.spell=spell;script.Cast(e);assert(caster.casts==1&&caster.last==spell&&caster.lastTarget==(target==1?&caster:&victim)&&!script.retries);
 if (target==2){caster.victim=nullptr;script.Cast(e);assert(caster.casts==1);caster.victim=&victim;caster.distance=max+1;script.Cast(e);assert(caster.casts==1&&script.retries==1);caster.distance=std::max(min,std::min(max,10.f));caster.los=false;script.Cast(e);assert(caster.casts==1&&script.retries==2);caster.los=true;}
 caster.result=SPELL_FAILED_OUT_OF_RANGE;int before=script.retries;script.Cast(e);assert(script.retries==before+1);
}
int main(){@CASES@}
