namespace Area52Thunderpaw{template<class A>unsigned PetDamage(A*,unsigned value){return value;}}
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <vector>
using uint32 = std::uint32_t; using int32 = std::int32_t;
constexpr int BASE_ATTACK = 0, OFF_ATTACK = 1, RANGED_ATTACK = 2, EFFECT_1 = 1, EFFECT_2 = 2;
constexpr int MELEE_HIT_NORMAL = 0, DOT = 1, DYNOBJ_AURA_TYPE = 1, SPELL_MISS_NONE = 0;
@CONSTANTS@
#define LOG_DEBUG(...)
template<class A, class B> A CalculatePct(A value, B percent) { return value * percent / 100; }
template<class A, class B> void AddPct(A& value, B percent) { value += value * percent / 100; }
bool roll_chance_f(float chance) { return chance >= 100; }
struct Unit; using Player = Unit; struct AuraEffect; struct DamageInfo;
struct SpellInfo
{
    uint32 Id = 0, SpellFamilyName = 0, DmgClass = 1, SchoolMask = 32;
    std::array<uint32, 3> SpellFamilyFlags{};
    struct Effect
    {
        uint32 Effect = 6;
        uint32 CalcValue(Unit*) const { return 0; }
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
struct AI { void OnCalculatePeriodicTickReceived(uint32&, Unit*) { } };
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
struct DamageInfo
{
    Unit* target; uint32 damage, absorb = 0, resist = 0;
    DamageInfo(Unit*, Unit* t, uint32 n, SpellInfo const*, uint32, int, uint32) : target(t), damage(n) { }
    uint32 GetAbsorb() const { return absorb; } uint32 GetResist() const { return resist; }
    uint32 GetDamage() const { return damage; }
};
void Unit::CalcAbsorbResist(DamageInfo& info)
{
    info.absorb = std::min(info.damage, info.target->absorb); info.damage -= info.absorb;
    info.resist = std::min(info.damage, info.target->resist); info.damage -= info.resist;
}
namespace AscensionFreePick { bool Applies(Unit const* unit) { return unit && unit->area; } }
namespace LocalLevelScaling
{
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
struct Manager { uint32 GetSpellTwinSource(uint32 id) const { return id; } } manager, *sSpellMgr = &manager;
struct Scripts
{
    uint32 actual = 0;
    void ModifyPeriodicDamageAurasTick(Unit*, Unit*, uint32&, SpellInfo const*) { }
    void OnPeriodicDamageResult(Unit*, Unit*, uint32 n, SpellInfo const*) { actual = n; }
} scripts, *sScriptMgr = &scripts;
struct AuraEffect
{
    SpellInfo info; SpellInfo const* m_spellInfo = &info; Base base;
    int32 amount = 100; int slot = 0; float crit = 0, m_area52PeriodicAgilityDamage = 0;
    bool affects = true;
    uint32 GetId() const { return info.Id; } SpellInfo const* GetSpellInfo() const { return &info; }
    int GetEffIndex() const { return slot; } int GetAuraType() const { return SPELL_AURA_PERIODIC_DAMAGE; }
    int32 GetAmount() const { return amount; } Base const* GetBase() const { return &base; }
    float GetCritChance() const { return crit; } bool CanApplyResilience() const { return true; }
    Guid GetCasterGUID() const { return {1}; } uint32 GetCasterLevel() const { return 80; }
    bool IsAffectedOnSpell(SpellInfo const*) const { return affects; }
    void SendTickImmune(Unit* target, Unit*) const { ++target->immunes; }
    void HandlePeriodicDamageAurasTick(Unit*, Unit*) const;
    float CalcPeriodicCritChance(Unit const*, Unit const*) const;
};
@TICK@
@CRIT@
void Run(uint32 id, int slot, uint32 family, uint32 damageClass, uint32 school,
    uint32 mask0, uint32 mask1, uint32 mask2)
{
    AuraEffect aura; aura.info.Id = id; aura.slot = slot; aura.info.SpellFamilyName = family;
    aura.info.DmgClass = damageClass; aura.info.SchoolMask = school;
    aura.info.SpellFamilyFlags = {mask0, mask1, mask2};
    Unit caster, target;
    assert(aura.CalcPeriodicCritChance(&caster, &target) == 0);
    AuraEffect permission; caster.permissions = {&permission};
    assert(aura.CalcPeriodicCritChance(&caster, &target) == 100);
    target.reduction = 25; assert(aura.CalcPeriodicCritChance(&caster, &target) == 75);
    permission.affects = false; assert(aura.CalcPeriodicCritChance(&caster, &target) == 0);
    assert(aura.CalcPeriodicCritChance(nullptr, &target) == 0); caster.permissions.clear();
    for (int amount : {-100, 0, 100})
        for (bool crit : {false, true})
            for (uint32 absorb : {0u, 20u, 1000u})
            {
                caster = {}; target = {}; target.health = 50; target.absorb = absorb; target.resist = 10;
                aura.amount = amount; aura.crit = crit ? 100 : 0;
                uint32 gross = amount > 0 ? uint32(amount) : 0; if (crit) gross = gross * 3 / 2;
                uint32 takenAbsorb = std::min(gross, absorb);
                uint32 takenResist = std::min(gross - takenAbsorb, 10u);
                uint32 dealt = gross - takenAbsorb - takenResist;
                aura.HandlePeriodicDamageAurasTick(&target, &caster);
                assert(target.logs == 1 && target.procs == 1 && target.last.damage == dealt);
                assert(target.last.absorb == takenAbsorb && target.last.resist == takenResist);
                assert(target.last.crit == crit && target.last.overkill == (dealt > 50 ? dealt - 50 : 0));
                assert(target.health == 50 - std::min(50u, dealt) && scripts.actual == std::min(50u, dealt));
                assert(target.procDamage == dealt && bool(target.procVictim & PROC_FLAG_TAKEN_DAMAGE) == bool(dealt));
                assert(bool(target.procEx & PROC_EX_ABSORB) == bool(takenAbsorb));
                assert(caster.doneQueries == 0 && target.takenQueries == 1);
            }
    aura.amount = 100; aura.crit = 0;
    for (int mode : {0, 1, 2})
    {
        target = {}; target.alive = mode != 0; target.immune = mode == 1; target.totem = mode == 2;
        aura.HandlePeriodicDamageAurasTick(&target, &caster);
        assert(target.logs == 0 && target.procs == 0 && target.health == 1000);
        assert(target.immunes == uint32(mode != 0));
    }
    target = {}; target.taken = 1.5f; aura.HandlePeriodicDamageAurasTick(&target, &caster);
    assert(target.last.damage == 150 && caster.doneQueries == 0);
    target = {}; aura.HandlePeriodicDamageAurasTick(&target, nullptr);
    assert(target.last.damage == 100 && target.procs == 1);
}
int main()
{
@CASES@
}
