#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
#include <cmath>
#include <chrono>
#define ASSERT(x) assert(x)
using TimePoint=std::chrono::steady_clock::time_point;
using uint16=std::uint16_t;using uint8=std::uint8_t;
constexpr int SPELLMOD_PROC_PER_MINUTE=99,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1;
constexpr unsigned PROC_ATTR_REQ_SPELLMOD=8,PROC_ATTR_USE_STACKS_FOR_CHARGES=16;
struct Aura;struct Player;struct AuraApplication{Player*target;Player*GetTarget()const{return target;}};struct Spell;
using uint32=uint32_t;using int32=int32_t;using SpellEffIndex=int;
constexpr int PROC_EX_CRITICAL_HIT=2;
constexpr int SPELL_DIRECT_DAMAGE=1,SPELL_DAMAGE_CLASS_MELEE=2,CREATURE_TYPE_DEMON=3,SPELLMOD_CHANCE_OF_SUCCESS=1,PROC_ATTR_REDUCE_PROC_60=1,SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,HEAL=1;
struct SpellInfo{uint32 SpellFamilyFlags[3]={};uint32 Id=828176;unsigned school=8,ManaCost=100,ManaCostPercentage=0;unsigned GetSchoolMask()const{return school;}int DmgClass=0;unsigned ProcChance=0;struct Time{int CastTime=1000;}*CastTimeEntry=nullptr;bool protectedResources=false;bool HasAttribute(int)const{return protectedResources;}bool IsRangedWeaponSpell()const{return false;}};
struct DamageInfo{int amount=100,type=1;uint32 GetDamage()const{return amount;}int GetDamageType()const{return type;}int GetAttackType()const{return 0;}};
struct Pet{bool alive=true,world=true;int type=3;bool IsAlive(){return alive;}bool IsInWorld(){return world;}int GetCreatureType(){return type;}};
struct Player{float costs[7]{};void ApplyModSignedFloatValue(unsigned field,float value,bool apply){costs[field]+=apply?value:-value;}float GetFloatValue(unsigned field)const{return costs[field];}bool IsPlayer(){return true;}bool area=true,alive=true;int base=1000,maximum=9000,level=80;float taken=1;int doneCalls=0;Pet*pet=nullptr;std::set<uint32>auras;bool MatchesSpellInteraction(uint32 id,uint32 original){return id==original||(id==997083&&original==403); }Player*ToPlayer(){return this;}Player*GetSpellModOwner(){return this;}Pet*GetPet(){return pet;}bool HasAura(uint32 id){return auras.count(id);}int speed=2000;int GetAttackTime(int){return speed;}float GetPPMProcChance(uint32,float,SpellInfo const*)const;Player*GetSpellModOwner()const{return const_cast<Player*>(this);}void ApplySpellMod(uint32,int,float&){}uint32 GetLevel(){return level;}bool IsAlive(){return alive;}uint32 GetCreateHealth(){return base;}uint32 SpellHealingBonusDone(Player*,SpellInfo const*,uint32 h,int,int){++doneCalls;return h+1000;}uint32 SpellHealingBonusTaken(Player*,SpellInfo const*,uint32 h,int){return h*taken;}};
using Unit=Player;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Cast{bool WasStationaryDuringCast(){return false;}};
struct ProcEventInfo{uint32 GetHitMask(){return hit;}uint32 hit=0;Player*target=nullptr;Player*GetActionTarget(){return target;}DamageInfo*damage=nullptr;SpellInfo*info=nullptr;Player*actor=nullptr;DamageInfo*GetDamageInfo(){return damage;}void*GetHealInfo(){return nullptr;}SpellInfo const*GetSpellInfo(){return info;}Player*GetActor(){return actor;}Spell*cast=nullptr;Spell*GetProcSpell(){return cast;}};
struct SpellProcEntry{float Chance=10,ProcsPerMinute=0;uint32 AttributesMask=0;};
struct Aura{uint32 id=28176;Player*player=nullptr;SpellInfo info;uint32 GetId()const{return id;}Player*GetCaster()const{return player;}SpellInfo const*GetSpellInfo()const{return &info;}float CalcProcChance(SpellProcEntry const&,ProcEventInfo&)const;
 unsigned m_procCharges=1,stacks=1,updates=0,cooldowns=0;bool removed=false,allow=true;
 bool IsUsingCharges()const{return true;}unsigned GetCharges()const{return m_procCharges;}
 bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return allow;}
 void SetNeedClientUpdateForTargets(){++updates;}
 void AddProcCooldown(SpellProcEntry const*,TimePoint){++cooldowns;}
 void Remove(){removed=true;stacks=0;}void ModStackAmount(int n){stacks+=n;}
 void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);
 void ConsumeProcCharges(SpellProcEntry const*);
 unsigned Required(SpellProcEntry const*,ProcEventInfo&)const;
};
template<class T>T CalculatePct(T value,int pct){return T(value*pct/100.f);}
struct Spell{std::set<Aura*>m_appliedMods;bool WasStationaryDuringCast(){return false;}int effectHandleMode=1,damage=3,m_damage=0,m_damageBeforeTakenMods=0;Player*unitTarget=nullptr,*m_originalCaster=nullptr;SpellInfo*m_spellInfo=nullptr;void EffectAscensionRestoreBaseHealthPct(SpellEffIndex);};
struct Manager {SpellProcEntry entry;SpellProcEntry const*GetSpellProcEntryForActor(uint32,Player*){return &entry;}SpellInfo const* GetSpellInfo(uint32){return nullptr;}}manager,*sSpellMgr=&manager;
namespace Area52MissileBarrage {template<class F>uint32 ChanceSource(uint32,F const&,uint32){return 0;}}
namespace Area52Steward {bool TimingApplies(Player*,uint32){return false;}}
unsigned Aura::Required(SpellProcEntry const* procEntry,ProcEventInfo& eventInfo)const{
@REQUIRED@
return 1;
}
@PPM@
@CHANCE@
@PREPARE@
@CONSUME@

constexpr unsigned AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,UNIT_FIELD_POWER_COST_MULTIPLIER=0;
constexpr int MAX_SPELL_SCHOOL=7;
struct AuraEffect{unsigned GetId()const{return 16246;}int GetAmount()const{return -30;}unsigned GetMiscValue()const{return 28;}void HandleModPowerCostPCT(AuraApplication const*,uint8,bool)const;
 bool CostEligible(SpellInfo const*spellInfo)const{
 @COST_GUARD@
 return true;
 }
};
@COST_HANDLER@
int nativeCost(Player const*caster,unsigned school,int powerCost){
 @COST_READ@
 @COST_STEP@
 return std::max(0,powerCost);
}
int main(){
 Player player;SpellInfo info;DamageInfo damage;ProcEventInfo event;
 event.actor=&player;event.info=&info;event.damage=&damage;info.DmgClass=SPELL_DAMAGE_CLASS_MELEE;
 Aura aura;aura.player=&player;SpellProcEntry entry;
 for (unsigned rank=1;rank<=3;++rank){
  aura.id=51527+rank;entry.ProcsPerMinute=2*rank;entry.Chance=100;
  for (int speed:{500,1000,2000,3600,5000}){
   player.speed=speed;
   assert(std::abs(aura.CalcProcChance(entry,event)-float(speed*2*rank)/600)<0.0001);
  }
 }
 assert(player.GetPPMProcChance(2000,0,nullptr)==0);
 Spell cast;event.cast=&cast;entry.AttributesMask=PROC_ATTR_REQ_SPELLMOD;
 for (unsigned id:{53817u,853817u,853818u})
  for (unsigned stacks=1;stacks<=5;++stacks){
   Aura helper;helper.player=&player;helper.id=id;helper.stacks=stacks;
   assert(!helper.Required(&entry,event));
   cast.m_appliedMods.insert(&helper);assert(helper.Required(&entry,event));
   helper.PrepareProcToTrigger(nullptr,event,TimePoint{});
   assert(helper.GetCharges()==0&&helper.updates==1&&helper.cooldowns==1);
   helper.ConsumeProcCharges(&entry);assert(helper.removed&&helper.stacks==0);
   cast.m_appliedMods.clear();
  }
 Aura helper;helper.player=&player;helper.stacks=5;
 info.protectedResources=true;
 helper.PrepareProcToTrigger(nullptr,event,TimePoint{});helper.ConsumeProcCharges(&entry);
 assert(!helper.removed&&helper.stacks==5&&helper.GetCharges()==1);
 info.protectedResources=false;helper.allow=false;
 helper.PrepareProcToTrigger(nullptr,event,TimePoint{});
 assert(helper.GetCharges()==1);
 event.cast=nullptr;assert(!helper.Required(&entry,event));
 {
  Player owner;AuraApplication app{&owner};AuraEffect reduction;reduction.HandleModPowerCostPCT(&app,1,true);
  for(unsigned school=0;school<7;++school)assert(nativeCost(&owner,school,100)==((28&(1u<<school))?70:100));
  SpellInfo castInfo;castInfo.ManaCost=100;castInfo.ManaCostPercentage=0;
  for(unsigned school:{1u,2u,4u,8u,16u,32u,64u}){castInfo.school=school;assert(reduction.CostEligible(&castInfo)==bool(school&28));}
  castInfo.school=8;castInfo.ManaCost=0;assert(!reduction.CostEligible(&castInfo));castInfo.ManaCostPercentage=5;assert(reduction.CostEligible(&castInfo));assert(!reduction.CostEligible(nullptr));castInfo.ManaCost=100;castInfo.ManaCostPercentage=0;
  Aura helper;helper.id=16246;helper.player=&owner;helper.m_procCharges=2;SpellProcEntry entry;entry.AttributesMask=0;
  ProcEventInfo castEvent;castEvent.actor=&owner;castEvent.info=&castInfo;
  helper.PrepareProcToTrigger(&app,castEvent,TimePoint{});helper.ConsumeProcCharges(&entry);assert(helper.GetCharges()==1&&!helper.removed);
  helper.PrepareProcToTrigger(&app,castEvent,TimePoint{});helper.ConsumeProcCharges(&entry);assert(helper.GetCharges()==0&&helper.removed);
  reduction.HandleModPowerCostPCT(&app,1,false);for(unsigned school=0;school<7;++school)assert(nativeCost(&owner,school,100)==100);
 }

}
