namespace Area52Thunderpaw{template<class A>unsigned PetDamage(A*,unsigned value){return value;}}
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <vector>
#include <climits>
using int64=std::int64_t;using uint32 = std::uint32_t; using int32 = std::int32_t;
constexpr int BASE_ATTACK = 0, OFF_ATTACK = 1, RANGED_ATTACK = 2, EFFECT_1 = 1, EFFECT_2 = 2;
constexpr int MELEE_HIT_NORMAL = 0, DOT = 1, DYNOBJ_AURA_TYPE = 1, SPELL_MISS_NONE = 0;
@CONSTANTS@
#define LOG_DEBUG(...)
template<class A, class B> A CalculatePct(A value, B percent) { return value * percent / 100; }
template<class A, class B> void AddPct(A& value, B percent) { value += value * percent / 100; }
bool roll_chance_f(float chance) { return chance >= 100; }
struct HealInfo;struct Unit;struct Battleground{void UpdatePlayerScore(Unit*,int,int){}};constexpr int SCORE_HEALING_DONE=0,ACHIEVEMENT_CRITERIA_TYPE_HEALING_DONE=0;using Player = Unit; struct AuraEffect; struct DamageInfo;
struct SpellInfo
{
    uint32 Id = 0, SpellFamilyName = 0, DmgClass = 1, SchoolMask = 32;
    std::array<uint32, 3> SpellFamilyFlags{};
    struct Effect
    {
        uint32 Effect = 6;
        uint32 CalcValue(Unit*) const { return 0; }
        float CalcValueMultiplier(Unit*) const { return 1; }
        bool IsAreaAuraEffect() const { return false; }
        bool IsTargetingArea() const { return false; }
    };
    std::array<Effect, 3> Effects{};
    bool HasAttribute(uint32) const { return false; }
    SpellSchoolMask GetSchoolMask() const { return SpellSchoolMask(SchoolMask); }
    SpellInfo const* GetFirstRankSpell() const { return this; }
};
struct Guid
{
    uint32 value = 0;
    bool operator==(Guid const& other) const {return value==other.value;}
    bool operator!=(Guid const& other) const { return value != other.value; }
};
struct Item { struct Template { int InventoryType = 17; } proto; Template const* GetTemplate() { return &proto; } };
struct CleanDamage
{
    uint32 mitigated_damage;
    CleanDamage(uint32, uint32 mitigation, int, int) : mitigated_damage(mitigation) { }
};
struct SpellPeriodicAuraLogInfo
{
    uint32 damage, overkill, absorb, resist; bool crit;
    SpellPeriodicAuraLogInfo(AuraEffect const*, uint32 d, int32 o, uint32 a, uint32 r, float, bool c)
        : damage(d), overkill(o), absorb(a), resist(r), crit(c) { }
};
struct AI { void OnCalculatePeriodicTickReceived(uint32&, Unit*) { } void HealReceived(Unit*,uint32&){} void HealDone(Unit*,uint32&){} };
struct Base
{
    uint32 type = 0;
    uint32 GetType() const { return type; }
    uint32 GetStackAmount() const { return 1; }
    bool IsReflected() const { return false; }
    AuraEffect const* GetEffect(int) const { return nullptr; }
};
struct Unit
{
    using AuraEffectList = std::vector<AuraEffect const*>;
    AuraEffectList permissions;
    bool alive = true, immune = false, totem = false, area = true, owner = true;
    uint32 health = 1000, absorb = 0, resist = 0, logs = 0, procs = 0, immunes = 0;
    uint32 procDamage = 0, procVictim = 0, procEx = 0, doneQueries = 0, takenQueries = 0;
    float taken = 1, chance = 100, reduction = 0;
    Guid guid{2}; SpellPeriodicAuraLogInfo last{nullptr, 0, 0, 0, 0, 0, false};
    Unit const* ToPlayer() const { return this; } Unit* ToPlayer() { return this; }
    Unit* GetSpellModOwner() const { return owner ? const_cast<Unit*>(this) : nullptr; }
    bool IsAIEnabled=false;uint32 maxHealth=1000,healingAbsorb=0,healLogs=0,effectiveHeal=0;uint32 healed=0;float threat=0;uint32 GetHealth()const{return health;}uint32 GetMaxHealth()const{return maxHealth;}void SetHealth(uint32 n){health=n;}int32 ModifyHealth(int32);bool IsClass(int)const{return false;}
    struct Threat{float*value;void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*){*value=n;}};Threat GetThreatMgr(){return {&threat};}
    uint32 SpellHealingBonusDone(Unit*,SpellInfo const*,uint32 n,int,int,float,uint32){return n;}
    uint32 SpellHealingBonusTaken(Unit*,SpellInfo const*,uint32 n,int,uint32){return n;}
    int32 HealBySpell(HealInfo&,bool=false);static int32 DealHeal(Unit*,Unit*,uint32);static void CalcHealAbsorb(HealInfo&);void SendHealSpellLog(HealInfo&,bool);Unit*ToCreature(){return this;}Unit*GetOwner(){return nullptr;}Battleground*GetBattleground(){return nullptr;}bool InBattleground(){return false;}void UpdateAchievementCriteria(int,int,int,Unit*){}
    void SendSpellNonMeleeDamageLog(Unit*target,SpellInfo const*,uint32 n,uint32,uint32 a,uint32 r,bool,int,bool c){++target->logs;target->last.damage=n;target->last.absorb=a;target->last.resist=r;target->last.crit=c;}
    bool IsAlive() const { return alive; } bool IsImmunedToDamage(Unit*, SpellInfo const*) const { return immune; }
    bool IsTotem() const { return totem; } bool IsFullHealth() const { return health == 1000; }
    bool HealthBelowPct(uint32) const { return false; } void RemoveAurasDueToSpell(uint32) { }
    bool HasAura(uint32) const { return false; } AI* GetAI() const { return nullptr; }
    bool IsCreature() const { return false; } bool IsPlayer() const { return true; }
    Unit* GetCharmerOrOwnerPlayerOrPlayerItself() const { return nullptr; }
    Item* GetWeaponForAttack(int, bool) const { return nullptr; }
    float GetUnitCriticalChance(int, Unit const*) const { return chance; }
    AuraEffectList const& GetAuraEffectsByType(uint32) const { return permissions; }
    bool MatchesSpellInteraction(uint32, uint32) const { return false; }
    AuraEffect const* GetAuraEffect(uint32, int) const { return nullptr; }
    float SpellDoneCritChance(Unit const*, SpellInfo const*, uint32, int, bool) const { return chance; }
    float SpellTakenCritChance(Unit const*, SpellInfo const*, uint32, float c, int, bool) const { return c - reduction; }
    int SpellHitResult(Unit*, SpellInfo const*, bool) const { return 0; }
    uint32 SpellDamageBonusDone(Unit*, SpellInfo const*, uint32 n, int, int, float, uint32, float*)
    { ++doneQueries; return n * 2; }
    uint32 SpellDamageBonusTaken(Unit*, SpellInfo const*, uint32 n, int, uint32, float*)
    { ++takenQueries; return uint32(n * taken); }
    static bool IsDamageReducedByArmor(uint32, SpellInfo const*, int) { return false; }
    static uint32 CalcArmorReducedDamage(Unit*, Unit*, uint32 n, SpellInfo const*, uint32) { return n; }
    static uint32 SpellCriticalDamageBonus(Unit*, SpellInfo const*, uint32 n, Unit*) { return n * 3 / 2; }
    bool IsControlledByPlayer() const { return true; }
    uint32 CalculateAOEDamageReduction(uint32 n, uint32, bool) const { return n; }
    Guid GetGUID() const { return guid; } uint32 GetShapeshiftForm() const { return 0; }
    static void ApplyResilience(Unit*, void*, int32*, bool, uint32) { }
    static void CalcAbsorbResist(DamageInfo&);
    static void DealDamageMods(Unit*, uint32&, uint32*) { }
    void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo* log) { ++logs; last = *log; }
    static uint32 DealDamage(Unit*, Unit* target, uint32 n, CleanDamage*, int, uint32, SpellInfo const*, bool)
    { uint32 actual = std::min(n, target->health); target->health -= actual; return actual; }
    static void ProcSkillsAndAuras(Unit*, Unit* target, uint32, uint32 victim, uint32 ex, uint32 n,
        int, SpellInfo const*, void*, int, void*, DamageInfo*)
    { ++target->procs; target->procDamage = n; target->procVictim = victim; target->procEx = ex; }
};
struct HealInfo{Unit*healer,*target;SpellInfo const*spell;uint32 amount,effective=0,absorb=0;HealInfo(Unit*a,Unit*b,uint32 n,SpellInfo const*i,uint32):healer(a),target(b),spell(i),amount(n){}Unit*GetHealer(){return healer;}Unit*GetTarget(){return target;}SpellInfo const*GetSpellInfo(){return spell;}uint32 GetHeal(){return amount;}void SetHeal(uint32 n){amount=n;}void SetEffectiveHeal(uint32 n){effective=n;}};
void Unit::CalcHealAbsorb(HealInfo&info){info.absorb=std::min(info.amount,info.target->healingAbsorb);info.amount-=info.absorb;}
void Unit::SendHealSpellLog(HealInfo&info,bool){++healLogs;healed=info.amount;effectiveHeal=info.effective;}

struct DamageInfo
{
    Unit* target; uint32 damage, absorb = 0, resist = 0;
    DamageInfo(Unit*, Unit* t, uint32 n, SpellInfo const*, uint32, int, uint32) : target(t), damage(n) { }
    uint32 GetAbsorb() const { return absorb; } uint32 GetResist() const { return resist; }
    uint32 GetDamage() const { return damage; }
    void LimitDamage(uint32 cap){damage=std::min(damage,cap);}
};
void Unit::CalcAbsorbResist(DamageInfo& info)
{
    info.absorb = std::min(info.damage, info.target->absorb); info.damage -= info.absorb;
    info.resist = std::min(info.damage, info.target->resist); info.damage -= info.resist;
}
namespace AscensionFreePick { bool Applies(Unit const* unit) { return unit && unit->area; } }
namespace LocalLevelScaling
{
    uint32 HealReceivedFor(Unit*,Unit*,SpellInfo const*,uint32 n){return n;}
    uint32 PersonalDamageHealthFor(Unit*, Unit* target) { return target->health; }
    uint32 ShownHealthFor(Unit*, Unit* target) { return target->health; }
}
namespace AscensionMysticEnchant
{
    uint32 BeastAndBladePeriodicBonus(Base const*, Unit*, uint32 n) { return n; }
    void BeastAndBladePeriodicHit(Base const*, Unit*, uint32) { }
}
namespace Area52Worldforged { uint32 Bonus(Unit*, Unit*, SpellInfo const*, uint32 n) { return n; } }
namespace Area52Holy { bool DamagingSpell(SpellInfo const*) { return false; } }
constexpr int CLASS_PALADIN=2;
struct Manager { uint32 GetFirstSpellInChain(uint32 id)const{return id;} uint32 GetSpellTwinSource(uint32 id) const { return id; } } manager, *sSpellMgr = &manager;
struct Scripts
{
    void OnHeal(Unit*,Unit*,uint32&){}void ModifyHealReceived(Unit*,Unit*,uint32&,SpellInfo const*,Unit*){}
    uint32 actual = 0;
    void ModifyPeriodicDamageAurasTick(Unit*, Unit*, uint32&, SpellInfo const*) { }
    void OnPeriodicDamageResult(Unit*, Unit*, uint32 n, SpellInfo const*) { actual = n; }
} scripts, *sScriptMgr = &scripts;
struct AuraEffect
{
    SpellInfo info; SpellInfo const* m_spellInfo = &info; Base base;
    int32 amount = 100; int slot = 0,m_effIndex=0; float crit = 0, m_area52PeriodicAgilityDamage = 0;
    bool affects = true;
    uint32 GetId() const { return info.Id; } SpellInfo const* GetSpellInfo() const { return &info; }
    int GetEffIndex() const { return slot; } int GetAuraType() const { return 53; }
    int32 GetAmount() const { return amount; } Base const* GetBase() const { return &base; }
    float GetCritChance() const { return crit; } bool CanApplyResilience() const { return true; }
    Guid GetCasterGUID() const { return {1}; } uint32 GetCasterLevel() const { return 80; }
    bool IsAffectedOnSpell(SpellInfo const*) const { return affects; }
    void SendTickImmune(Unit* target, Unit*) const { ++target->immunes; }
    void HandlePeriodicHealthLeechAuraTick(Unit*, Unit*) const;
    float CalcPeriodicCritChance(Unit const*, Unit const*) const;
};
@HEAL_NATIVE@
@TICK@
@CRIT@

int main(){
 for(int amount:{-100,0,100})for(bool crit:{false,true})for(uint32 absorb:{0u,20u,1000u})for(uint32 health:{50u,1000u}){
 AuraEffect aura;aura.info.Id=689;aura.amount=amount;aura.crit=crit?100:0;
 Unit caster,target;caster.health=100;target.health=health;target.absorb=absorb;target.resist=10;
 uint32 gross=amount>0?amount:0;if(crit)gross=gross*3/2;uint32 a=std::min(gross,absorb),r=std::min(gross-a,10u),dealt=std::min(gross-a-r,health);
 aura.HandlePeriodicHealthLeechAuraTick(&target,&caster);
 assert(target.health==health-dealt&&target.logs==1&&target.last.damage==dealt&&target.last.absorb==a&&target.last.resist==r);
 assert(target.procs==1&&target.procDamage==dealt&&scripts.actual==dealt&&caster.healed==dealt&&caster.threat==dealt*0.5f);
 }
 AuraEffect aura;Unit caster,target;target.immune=true;aura.HandlePeriodicHealthLeechAuraTick(&target,&caster);assert(target.immunes==1&&!target.logs&&!caster.healed);
 target={};target.alive=false;aura.HandlePeriodicHealthLeechAuraTick(&target,&caster);assert(!target.logs);
 target={};caster.alive=false;aura.HandlePeriodicHealthLeechAuraTick(&target,&caster);assert(target.health==900&&!caster.healed);
 target={};aura.HandlePeriodicHealthLeechAuraTick(&target,nullptr);assert(target.health==900&&target.procs==1);
for(unsigned hp:{1u,50u,999u,1000u})for(unsigned absorb:{0u,20u,1000u}){AuraEffect aura;aura.info.Id=689;Unit caster,target;caster.health=hp;caster.healingAbsorb=absorb;aura.HandlePeriodicHealthLeechAuraTick(&target,&caster);unsigned net=100-std::min(100u,absorb),gain=std::min(net,1000u-hp);assert(target.health==900&&caster.health==hp+gain&&caster.healed==net&&caster.effectiveHeal==gain&&caster.healLogs==1&&caster.threat==gain*.5f);}

}
