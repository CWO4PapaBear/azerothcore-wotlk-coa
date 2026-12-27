#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using SpellEffIndex=int;using DamageEffectType=int;using WeaponAttackType=int;
@CONSTANTS@
constexpr int DOT=2,HEAL=3,BASE_ATTACK=0,RANGED_ATTACK=2,EFFECT_0=0,EFFECT_1=1,MAX_SPELL_EFFECTS=3,UNIT_AURA_TYPE=0,DYNOBJ_AURA_TYPE=1,MELEE_HIT_NORMAL=0,SELF_DAMAGE=5,RATE_THREAT_HEALING=0;
#define LOG_DEBUG(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
struct Unit;using Player=Unit;struct SpellInfo;struct AuraEffect;struct HealInfo;struct SpellPeriodicAuraLogInfo;
template<class A,class B>A& AddPct(A& a,B b){a+=a*b/100;return a;}template<class A,class B>int CalculatePct(A a,B b){return int(a*b/100);}bool roll_chance_f(float chance){return chance>=100;}
float ApplyAscensionCoefficientMods(SpellInfo const*,bool,bool,float n){return n;}
namespace AscensionFreePick {bool Applies(Unit const*){return true;}}
namespace AscensionBattlegroundCombat {int32 StatTermHealingPower(Unit const*,SpellInfo const*,uint8,int32 n){return n;}float StatTermAttackPower(Unit const*,SpellInfo const*,uint8,int,float n){return n;}}
namespace LocalLevelScaling {uint32 HealReceivedFor(Unit*,Unit*,SpellInfo const*,uint32 n){return n;}}
struct SpellEffectInfo {unsigned Effect=0,ApplyAuraName=0;float BonusMultiplier=0;};
struct SpellInfo {unsigned TargetAuraState=0,Id=755,SpellFamilyName=5,DmgClass=1,BaseLevel=0,SpellLevel=0,MaxLevel=80,ManaPerSecond=5,SchoolMask=32;bool IgnoreSpellLevelPenalty=false,AscensionInheritsResolvedAmount=false;std::array<unsigned,3> SpellFamilyFlags{};std::array<SpellEffectInfo,3> Effects{};unsigned GetSchoolMask()const{return SchoolMask;}bool HasAttribute(unsigned attr)const{return attr==SPELL_ATTR2_NO_TARGET_PER_SECOND_COST;}bool IsRangedWeaponSpell()const{return false;}bool HasAura(unsigned type)const{for(auto const&e:Effects)if(e.Effect==6&&e.ApplyAuraName==type)return true;return false;}};
struct Spell {SpellInfo const* info;float m_area52FavorHealingPct=0;SpellInfo const* GetSpellInfo(){return info;}};
struct AI {void OnCalculatePeriodicTickReceived(uint32&,Unit*){}};
struct CleanDamage {CleanDamage(int,int,int,int){}};
struct SpellBonusEntry {float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};
struct Manager {unsigned GetSpellTwinSource(unsigned id)const{return id;}unsigned GetFirstSpellInChain(unsigned id)const{auto i=roots.find(id);return i==roots.end()?id:i->second;}std::map<unsigned,SpellBonusEntry> bonus;std::map<unsigned,unsigned> roots;SpellBonusEntry const* GetSpellBonusData(unsigned id){auto i=bonus.find(id);if(i!=bonus.end())return &i->second;i=bonus.find(roots[id]);return i==bonus.end()?nullptr:&i->second;}}manager;auto* sSpellMgr=&manager;
struct Unit {
 using AuraEffectList=std::vector<AuraEffect*>;AuraEffectList empty;bool alive=true,immune=false;unsigned level=80;int health=1,maxHealth=10000;float sp=0,taken=1,done=1;uint32 healingAbsorb=0,damageAbsorb=0;unsigned queries=0,logs=0,procs=0,selfDamage=0;float threat=0;Spell* m_spellModTakingSpell=nullptr;Unit* source=nullptr;
 void RemoveAurasDueToSpell(unsigned){assert(false);}void CastSpell(Unit*,unsigned,bool){assert(false);}unsigned GetGUID()const{return 7;}bool HasAura(unsigned)const{return false;}bool HasAuraState(unsigned,SpellInfo const*,Unit*)const{return false;}void RemoveAura(unsigned,unsigned){}bool IsCreature()const{return false;}bool IsTotem()const{return false;}bool IsPlayer()const{return true;}bool IsControlledByPlayer()const{return true;}unsigned GetLevel()const{return level;}Unit* ToPlayer(){return this;}Unit* GetOwner(){return nullptr;}bool IsAlive()const{return alive;}bool IsFullHealth()const{return health>=maxHealth;}bool HealthBelowPct(unsigned pct)const{return health*100<maxHealth*int(pct);}bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*){return immune;}
 AuraEffectList const& GetAuraEffectsByType(unsigned){return empty;}AuraEffect* GetDummyAuraEffect(unsigned,unsigned,unsigned){return nullptr;}float SpellPctHealingModsDone(Unit*,SpellInfo const*,int){return 1;}int SpellBaseHealingBonusDone(unsigned){++queries;return int(sp);}float GetTotalAttackPowerValue(int){return 0;}Unit* GetSpellModOwner(){return nullptr;}template<class T>void ApplySpellMod(unsigned,unsigned,T&){}AuraEffect* GetAuraEffect(unsigned,unsigned){return nullptr;}AuraEffect* GetAuraEffect(unsigned,unsigned,unsigned,unsigned){return nullptr;}int GetMaxNegativeAuraModifier(unsigned){return 0;}int GetMaxPositiveAuraModifier(unsigned){return 0;}int GetMaxHealth(){return maxHealth;}int GetCreateHealth(){return maxHealth;}int CountPctFromMaxHealth(int n){return maxHealth*n/100;}float GetTotalAuraMultiplier(unsigned){return done;}uint32 SpellHealingBonusTaken(Unit*,SpellInfo const*,uint32 n,int,unsigned=1){return uint32(n*taken);}bool IsClass(unsigned){return false;}AI* GetAI(){return nullptr;}Unit& GetThreatMgr(){return *this;}void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*){threat+=n;}
 static uint32 SpellCriticalHealingBonus(Unit*,SpellInfo const*,uint32 n,Unit*){return n*3/2;}static void CalcHealAbsorb(HealInfo&);static int32 DealHeal(Unit*,Unit*,uint32);void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*);static void DealDamageMods(Unit*,uint32&,uint32*);static void DealDamage(Unit*,Unit*,uint32,CleanDamage*,int,unsigned,SpellInfo const*,bool);template<class... A>static void ProcSkillsAndAuras(Unit*,Unit* target,A...){++target->procs;}
 uint32 SpellHealingBonusDone(Unit*,SpellInfo const*,uint32,DamageEffectType,uint8,float=0,uint32=1);float CalculateLevelPenalty(SpellInfo const*)const;
};
struct Aura {Unit* target=nullptr;unsigned type=UNIT_AURA_TYPE,stack=1;bool permanent=false,item=false;int GetDuration()const{return 18000;}bool IsPermanent(){return permanent;}unsigned GetType(){return type;}unsigned GetStackAmount(){return stack;}bool GetCastItemGUID(){return item;}Unit* GetUnitOwner(){return target;}};
struct AuraEffect {int32 m_amount=0;SpellInfo const* m_spellInfo=nullptr;Aura* base=nullptr;float crit=0;unsigned immunes=0;SpellInfo const* GetSpellInfo()const{return m_spellInfo;}Aura* GetBase()const{return base;}unsigned GetAuraType()const{return 8;}unsigned GetEffIndex()const{return 0;}float GetPctMods()const{return 0;}float GetCritChance()const{return crit;}unsigned GetId()const{return m_spellInfo->Id;}int GetMiscValue()const{return 0;}int GetAmount()const{return m_amount;}bool IsAffectedOnSpell(SpellInfo const*)const{return true;}void SendTickImmune(Unit*,Unit*)const{++const_cast<AuraEffect*>(this)->immunes;}unsigned GetCasterGUID()const{return 7;}
 Unit*GetCaster()const{return base?base->target:nullptr;}void Snapshot(Unit*){int32 amount=m_amount;switch(GetAuraType()){}m_amount=amount;}
 void HandlePeriodicHealAurasTick(Unit*,Unit*)const;
};
struct HealInfo {Unit* caster;Unit* target;uint32 heal,effective=0,absorb=0;HealInfo(Unit* a,Unit* b,uint32 n,SpellInfo const*,unsigned):caster(a),target(b),heal(n){}uint32 GetHeal()const{return heal;}uint32 GetEffectiveHeal()const{return effective;}uint32 GetAbsorb()const{return absorb;}void SetEffectiveHeal(unsigned n){effective=n;}};
struct SpellPeriodicAuraLogInfo {unsigned id,heal,overheal,absorb;bool crit;SpellPeriodicAuraLogInfo(AuraEffect const* e,unsigned h,unsigned o,unsigned a,int,float,bool c):id(e->GetId()),heal(h),overheal(o),absorb(a),crit(c){}};
void Unit::CalcHealAbsorb(HealInfo& h){h.absorb=std::min(h.heal,h.target->healingAbsorb);h.heal-=h.absorb;}
int32 Unit::DealHeal(Unit* source,Unit* target,uint32 n){target->source=source;int gain=std::min(int(n),target->maxHealth-target->health);target->health+=gain;return gain;}
void Unit::SendPeriodicAuraLog(SpellPeriodicAuraLogInfo* p){assert(p->heal>=p->overheal);++logs;}
void Unit::DealDamageMods(Unit* target,uint32& n,uint32* absorb){*absorb=std::min(n,target->damageAbsorb);n-=*absorb;}
void Unit::DealDamage(Unit* a,Unit* b,uint32 n,CleanDamage*,int type,unsigned,SpellInfo const*,bool){assert(a==b&&type==SELF_DAMAGE);b->selfDamage+=n;b->health=std::max(0,b->health-int(n));b->alive=b->health>0;}
struct Scripts {void ModifyPeriodicDamageAurasTick(Unit*,Unit*,uint32&,SpellInfo const*){}void ModifyHealReceived(Unit*,Unit*,uint32&,SpellInfo const*){}}scripts;auto* sScriptMgr=&scripts;
struct World {float getRate(int){return .5f;}}world;auto* sWorld=&world;
@NATIVE@
