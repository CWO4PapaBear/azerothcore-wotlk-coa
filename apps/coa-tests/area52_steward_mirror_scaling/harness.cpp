#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;using SpellSchoolMask=int;using Stats=int;using AuraEffectHandleModes=int;
constexpr int SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_FROST=16,PLAYER_PET_SPELL_POWER=1,IN_MILLISECONDS=1000,IMMUNITY_STATE=1,SPELL_BLOCK_TYPE_POSITIVE=1,SPELL_AURA_MOD_ATTACK_POWER=99,SPELL_AURA_MOD_ATTACK_POWER_PCT=166,SPELL_AURA_MOD_STAT=29,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137;
int CalculatePct(int x,int pct){return x*pct/100;}
struct Creature;
struct Unit{Unit* owner=nullptr;bool pet=false,player=true;int stat=100,resistance=100,sp=1000;uint32 visibleSP=0;std::set<int> immunities;Unit* GetOwner(){return owner;}int GetResistance(int){return resistance;}int GetStat(int){return stat;}int SpellBaseDamageBonusDone(int school){assert(school==16);return sp;}bool IsPlayer(){return player;}bool IsPet(){return pet;}void SetUInt32Value(int,uint32 n){visibleSP=n;}void ApplySpellImmune(int,int,int type,bool positive,int){assert(positive);immunities.insert(type);}static void Kill(Creature*,Creature*);};
struct SpellInfo{struct Effect{int MiscValue=0;}Effects[3];};
struct AuraEffect{SpellInfo info;int type=29;SpellInfo const* GetSpellInfo()const{return &info;}int GetEffIndex()const{return 0;}int GetAuraType()const{return type;}};
struct Scaling{Unit* unit;Unit* GetUnitOwner(){return unit;}
@CalculateResistanceAmount@
@CalculateStatAmount@
@CalculateAPAmount@
@CalculateSPAmount@
@HandleEffectApply@
@CalcPeriodic@
};
enum class DeathState{Alive,Corpse,Dead};
enum{TEMPSUMMON_MANUAL_DESPAWN,TEMPSUMMON_DESPAWNED,TEMPSUMMON_TIMED_DESPAWN,TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT,TEMPSUMMON_TIMED_DESPAWN_OOC_ALIVE,TEMPSUMMON_CORPSE_TIMED_DESPAWN,TEMPSUMMON_CORPSE_DESPAWN,TEMPSUMMON_DEAD_DESPAWN,TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN,TEMPSUMMON_TIMED_OR_DEAD_DESPAWN};
#define LOG_ERROR(...) ((void)0)
struct Creature:Unit{DeathState m_deathState=DeathState::Alive;int updates=0;void Update(uint32){++updates;}};
void Unit::Kill(Creature* attacker,Creature* victim){assert(attacker==victim);victim->m_deathState=DeathState::Corpse;}
struct BasicEvent{virtual ~BasicEvent()=default;virtual bool Execute(uint64,uint32)=0;};
@DEATH@
struct TempSummon:Creature{int m_type=TEMPSUMMON_TIMED_DESPAWN;uint32 m_timer=30000,m_lifetime=30000;int removals=0;bool combat=false;void UnSummon(){++removals;m_type=TEMPSUMMON_DESPAWNED;}bool IsInCombat(){return combat;}bool IsAlive(){return m_deathState==DeathState::Alive;}uint32 GetEntry(){return 31216;}void Update(uint32);};
@UPDATE@
int main(){Unit owner,image;image.owner=&owner;image.pet=false;image.player=false;Scaling s{&image};AuraEffect effect;bool recalc=false;
 for(int value:{-100,0,100,1000}){owner.resistance=owner.stat=owner.sp=value;int amount=999;effect.info.Effects[0].MiscValue=1;s.CalculateResistanceAmount(&effect,amount,recalc);assert(amount==std::max(0,value)*35/100);for(int school:{2,4,8,16,32,64}){effect.info.Effects[0].MiscValue=school;s.CalculateResistanceAmount(&effect,amount,recalc);assert(amount==std::max(0,value)*40/100);}for(int stat:{2,3}){effect.info.Effects[0].MiscValue=stat;s.CalculateStatAmount(&effect,amount,recalc);assert(amount==std::max(0,value)*30/100);}s.CalculateSPAmount(&effect,amount,recalc);assert(amount==std::max(0,value)*33/100&&owner.visibleSP==uint32(amount));amount=0;s.CalculateAPAmount(&effect,amount,recalc);assert(amount==0);}
 for(int type:{29,99,13,22}){effect.type=type;s.HandleEffectApply(&effect,0);assert(image.immunities.contains(type));}assert(image.immunities.contains(166)&&image.immunities.contains(137));
 bool periodic=false;int32 amplitude=0;s.CalcPeriodic(&effect,periodic,amplitude);assert(!periodic&&amplitude==0);image.pet=true;s.CalcPeriodic(&effect,periodic,amplitude);assert(periodic&&amplitude==2000);image.immunities.clear();s.HandleEffectApply(&effect,0);assert(image.immunities.empty());image.owner=nullptr;int amount=42;s.CalculateSPAmount(&effect,amount,recalc);assert(amount==42);

 for(bool combat:{false,true}){TempSummon image;image.combat=combat;image.Update(29499);assert(image.removals==0&&image.m_timer==501);DeathEvent event(image);assert(event.Execute(29500,1));assert(image.m_deathState==DeathState::Corpse);image.Update(500);assert(image.removals==0&&image.m_timer==1);image.Update(1);assert(image.removals==1);image.Update(1);assert(image.removals==1);}
 TempSummon early;early.m_deathState=DeathState::Dead;early.Update(1);assert(early.removals==1);TempSummon delayed;delayed.Update(45000);assert(delayed.removals==1);
}
