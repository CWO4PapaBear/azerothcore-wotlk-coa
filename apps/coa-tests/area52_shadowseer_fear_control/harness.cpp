
#include <cassert>
#include <cstdint>
#include <vector>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;
@ENUMS@
constexpr int AURA_EFFECT_HANDLE_REAL=1,SPELL_AURA_MOD_FEAR=7,MOTION_SLOT_CONTROLLED=1,FLEEING_MOTION_TYPE=2,CONFIG_CREATURE_FAMILY_FLEE_DELAY=0,AURA_REMOVE_BY_ENEMY_SPELL=1,AURA_REMOVE_BY_DEFAULT=0;
struct Unit;struct AuraApplication;
struct World{int getIntConfig(int){return 5000;}}world;auto*sWorld=&world;
struct Scripts{int ack=0;void AnticheatSetRootACKUpd(Unit*){++ack;}}scripts;auto*sScriptMgr=&scripts;
namespace AscensionFreePick{bool Applies(Unit*){return false;}}
struct AuraRef{unsigned GetCasterGUID()const{return 77;}}ref;
namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned);}
struct Motion{int calls=0,expired=0,type=0,delay=-1;Unit*source=nullptr;void MoveFleeing(Unit*u,int d){++calls;source=u;delay=d;type=FLEEING_MOTION_TYPE;}int GetMotionSlotType(int){return type;}void MovementExpired(){++expired;type=0;}};
struct Unit
{
 bool player=false,alive=true,fearAura=false,stunAura=false,rootAura=false,confuseAura=false,rooted=false,dbRoot=false;unsigned state=0,target=88;int stopped=0,caststop=0,melee=0,stuns=0,roots=0,confuses=0,controls=0,removes=0;bool control=true;
 Unit*m_movedByPlayer=nullptr;Unit*victim=nullptr;Unit*helper=nullptr;Motion motion;
 bool HasUnitState(unsigned v){return state&v;}void AddUnitState(unsigned v){state|=v;}void ClearUnitState(unsigned v){state&=~v;}
 bool IsPlayer(){return player;}bool IsCreature(){return !player;}bool IsAlive(){return alive;}Unit*ToPlayer(){return this;}Unit*ToCreature(){return this;}
 bool HasFearAura(){return fearAura;}bool HasStunAura(){return stunAura;}bool HasRootAura(){return rootAura;}bool HasConfuseAura(){return confuseAura;}bool HasAura(unsigned){return false;}void*GetVehicle(){return nullptr;}
 Unit&GetMovementTemplate(){return *this;}bool IsRooted(){return dbRoot;}std::vector<AuraRef*>GetAuraEffectsByType(int){return {&ref};}
 Unit*getAttackerForHelper(){return helper;}Unit*GetVictim(){return victim;}unsigned GetGUID(){return 42;}
 void SetTarget(unsigned v=0){target=v;}Motion*GetMotionMaster(){return &motion;}void StopMoving(){++stopped;}void CastStop(int=0,bool=true){++caststop;}void SendMeleeAttackStop(){++melee;}
 void SetClientControl(Unit*,bool v){++controls;control=v;}void SetStunned(bool v){stuns+=v;}void SetRooted(bool v){roots+=v;rooted=v;}void SetConfused(bool v){confuses+=v;}
 void SetFeared(bool,Unit* =nullptr,bool=false);void SetControlled(bool,UnitState,Unit* =nullptr,bool=false);void RemoveAura(AuraApplication*,int){++removes;}
};
Unit*accessed=nullptr;namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned){return accessed;}}
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct DamageInfo{unsigned value;unsigned GetDamage(){return value;}};struct ProcEventInfo{DamageInfo*damage;DamageInfo*GetDamageInfo(){return damage;}};
struct AuraEffect
{
 Unit*caster;int amount=100;unsigned id=5782;Unit*GetCaster()const{return caster;}int GetAmount()const{return amount;}void SetAmount(int v){amount=v;}unsigned GetId()const{return id;}
 void HandleModFear(AuraApplication const*,uint8,bool)const;void HandleBreakableCCAuraProc(AuraApplication*,ProcEventInfo&);
};
@NATIVE@
int main()
{
 for (bool player:{false,true})for (bool mover:{false,true})
 {
  Unit source,target,driver,victim;target.player=player;target.victim=&victim;if (mover)target.m_movedByPlayer=&driver;
  AuraApplication app{&target};AuraEffect effect{&source};target.state=UNIT_STATE_MELEE_ATTACKING;
  effect.HandleModFear(&app,0,true);assert(!target.motion.calls);
  effect.HandleModFear(&app,AURA_EFFECT_HANDLE_REAL,true);
  assert(target.HasUnitState(UNIT_STATE_FLEEING)&&!target.HasUnitState(UNIT_STATE_MELEE_ATTACKING));
  assert(target.motion.calls==1&&target.motion.source==&source&&target.motion.delay==0&&target.target==0&&target.caststop==1&&target.melee==1);
  assert(driver.controls==(player&&mover?1:0));if (player&&mover)assert(!driver.control);
  effect.HandleModFear(&app,AURA_EFFECT_HANDLE_REAL,true);assert(target.motion.calls==1);
  target.fearAura=true;effect.HandleModFear(&app,AURA_EFFECT_HANDLE_REAL,false);assert(target.HasUnitState(UNIT_STATE_FLEEING)&&!target.motion.expired);
  target.fearAura=false;effect.HandleModFear(&app,AURA_EFFECT_HANDLE_REAL,false);
  assert(!target.HasUnitState(UNIT_STATE_FLEEING)&&target.motion.expired==1&&target.stopped==1&&target.target==victim.GetGUID());
  if (player&&mover)assert(driver.control&&driver.controls==2);
 }
 Unit source,target;AuraApplication app{&target};AuraEffect effect{&source};
 target.state=UNIT_STATE_STUNNED;effect.HandleModFear(&app,1,true);assert(target.HasUnitState(UNIT_STATE_FLEEING)&&!target.motion.calls);
 accessed=&source;target.fearAura=true;target.SetControlled(false,UNIT_STATE_STUNNED);assert(target.motion.calls==1&&target.motion.source==&source);
 target.rootAura=true;target.fearAura=false;effect.HandleModFear(&app,1,false);assert(target.rooted);
 target=Unit{};target.alive=false;target.SetFeared(false);assert(!target.motion.expired&&!target.stopped);
 target=Unit{};target.SetFeared(true,&source,false);assert(target.motion.delay==5000);
 for (unsigned damage:{0u,1u,99u,100u,101u}){target.removes=0;effect.amount=100;DamageInfo info{damage};ProcEventInfo event{&info};effect.HandleBreakableCCAuraProc(&app,event);assert(target.removes==(damage>=100?1:0));if (damage<100)assert(effect.amount==int(100-damage));}
 target.removes=0;effect.amount=100;DamageInfo info{40};ProcEventInfo event{&info};effect.HandleBreakableCCAuraProc(&app,event);effect.HandleBreakableCCAuraProc(&app,event);assert(effect.amount==20&&!target.removes);info.value=20;effect.HandleBreakableCCAuraProc(&app,event);assert(target.removes==1);
}
