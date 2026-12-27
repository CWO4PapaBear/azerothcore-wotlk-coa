#include "Area52LifeTap.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <initializer_list>
#include <map>
#include <set>
#include <vector>
using uint32 = std::uint32_t; using int32 = std::int32_t;
using SpellEffIndex = int; using SpellCastResult = int;
constexpr int POWER_MANA = 0, EFFECT_0 = 0, SPELL_CAST_OK = 0, SPELL_FAILED_FIZZLE = 1;
constexpr int SPELL_SCHOOL_MASK_SHADOW = 32, SPELLFAMILY_WARLOCK = 5, SPELL_AURA_ADD_FLAT_MODIFIER = 107;
constexpr int SPELL_WARLOCK_LIFE_TAP_ENERGIZE = 31818, SPELL_WARLOCK_LIFE_TAP_ENERGIZE_2 = 32553;
constexpr int WARLOCK_ICON_ID_IMPROVED_LIFE_TAP = 208, WARLOCK_ICON_ID_MANA_FEED = 1982;
template<class A,class B> void AddPct(A& value,B pct) { value += value*pct/100; }
template<class A,class B> auto CalculatePct(A value,B pct) { return value*pct/100; }
template<class A,class B> void ApplyPct(A& value,B pct) { value = value*pct/100; }
struct AuraEffect { int amount = 0; int GetAmount() const { return amount; } };
struct Unit
{
    bool player = true, area = true;
    uint32 health = 1000, maximum = 1000, manaMaximum = 2000;
    int sp = 1000; AuraEffect improved, feed;
    struct Cast { Unit* target; uint32 id; int amount; bool triggered; };
    std::vector<Cast> casts;
    bool IsPlayer() const { return player; } Unit* ToPlayer() { return player ? this : nullptr; }
    uint32 GetHealth() const { return health; } uint32 GetMaxHealth() const { return maximum; }
    uint32 GetMaxPower(int) const { return manaMaximum; }
    int SpellBaseDamageBonusDone(int) const { return sp; }
    void ModifyHealth(int amount) { assert(amount <= 0 && health > uint32(-amount)); health -= uint32(-amount); }
    AuraEffect const* GetDummyAuraEffect(int,int,int) const { return improved.amount ? &improved : nullptr; }
    AuraEffect const* GetAuraEffect(int,int,int,int) const { return feed.amount ? &feed : nullptr; }
    void CastCustomSpell(Unit* target,uint32 id,int* amount,void*,void*,bool triggered,void* = nullptr)
    { casts.push_back({target,id,*amount,triggered}); }
    void CastSpell(Unit* target,uint32 id,bool triggered) { casts.push_back({target,id,0,triggered}); }
};
using Player = Unit;
namespace AscensionFreePick { bool enabled = true; bool Enabled() { return enabled; } bool Applies(Unit const* p) { return enabled && p && p->area; } }
struct SpellBonusEntry { float direct_damage = .5; };
struct Manager { SpellBonusEntry bonus; SpellBonusEntry const* GetSpellBonusData(uint32) { return &bonus; } } manager,*sSpellMgr = &manager;
struct SpellInfo
{
    uint32 Id = 1454;
    struct Effect { int CalcValue() const { return 6; } };
    Effect Effects[3];
};
struct Hook { void operator+=(int) { } };
struct SpellScript
{
    Unit* caster = nullptr; Unit* target = nullptr; SpellInfo info;
    std::set<uint32> available{31818,32553,85059};
    Hook OnEffectHitTarget,OnCheckCast;
    virtual bool Load() { return true; } virtual bool Validate(SpellInfo const*) { return true; } virtual void Register() { }
    Unit* GetCaster() const { return caster; } Unit* GetHitUnit() const { return target; }
    SpellInfo const* GetSpellInfo() const { return &info; } int GetEffectValue() const { return 6; }
    bool ValidateSpellInfo(std::initializer_list<uint32> ids) const
    { return std::all_of(ids.begin(),ids.end(),[this](uint32 id) { return available.contains(id); }); }
};
#define PrepareSpellScript(...)
#define SpellEffectFn(...) 0
#define SpellCheckCastFn(...) 0
@HANDLER@
namespace Penalty
{
using AuraType = uint32; using SpellGroup = uint32;
constexpr uint32 SPELL_AURA_MOD_DAMAGE_PERCENT_DONE = 79, SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE = 137;
constexpr uint32 DISPEL_ENRAGE = 9;
struct Unit;
namespace Area52WrathPetEffects { bool IsOwnedArea52Pet(Unit const*) { return false; } }
constexpr uint32 SPELL_AURA_ASCENSION_MOD_HEALING_RECEIVED_PCT = 319;
struct Info { uint32 Id = 85059, Dispel = 0; };
struct AuraEffect
{
    int amount = 0; Info info;
    uint32 GetId() const { return info.Id; }
    int GetAmount() const { return amount; } Info const* GetSpellInfo() const { return &info; }
    uint32 GetEffIndex() const { return 0; }
};
struct Manager
{
    bool AddSameEffectStackRuleSpellGroups(Info const*,uint32,AuraType,int,std::map<SpellGroup,int>&) const { return false; }
} manager,*sSpellMgr = &manager;
struct Unit
{
    using AuraEffectList = std::vector<AuraEffect const*>;
    AuraEffectList effects;
    bool HasAura(uint32) const { return false; }
    ::Unit const* ToPlayer() const { return nullptr; }
    Unit const* GetCharmerOrOwner() const { return nullptr; }
    AuraEffectList const& GetAuraEffectsByType(AuraType type) const { assert(type == 319); return effects; }
    float GetTotalAuraMultiplier(AuraType,std::function<bool(AuraEffect const*)> const&) const;
    float GetTotalAuraMultiplier(AuraType type) const { return GetTotalAuraMultiplier(type,[](AuraEffect const*) { return true; }); }
    float Healing(float base) const
    {
        float TakenTotalMod = 1;
@HEALING@
        return base*TakenTotalMod;
    }
};
int32 Area52ConsecratedGroundAmount(AuraEffect const*,Unit const*) { return 0; }
@MULTIPLIER@
}
int main()
{
    for (uint32 healthMax : {100u,1000u,20000u})
        for (uint32 manaMax : {100u,1000u,20000u})
        {
            uint32 cost = std::max(healthMax,manaMax)*6/100;
            for (uint32 health : {cost-1,cost,cost+1})
            {
                Unit caster; caster.maximum = healthMax; caster.manaMaximum = manaMax; caster.health = health;
                spell_warl_life_tap tap; tap.caster = tap.target = &caster;
                assert(tap.Load() && tap.Validate(&tap.info));
                assert(tap.CheckCast() == (health > cost ? SPELL_CAST_OK : SPELL_FAILED_FIZZLE));
                tap.HandleDummy(0);
                if (health <= cost) { assert(caster.health == health && caster.casts.empty()); continue; }
                assert(caster.health == health-cost && caster.casts.size() == 2);
                assert(caster.casts[0].id == 31818 && caster.casts[0].amount == int(cost) && caster.casts[0].target == &caster && caster.casts[0].triggered);
                assert(caster.casts[1].id == 85059 && caster.casts[1].target == &caster && caster.casts[1].triggered);
            }
        }
    Unit caster; spell_warl_life_tap tap; tap.caster = tap.target = &caster;
    caster.health = 121; assert(tap.CheckCast() == SPELL_CAST_OK); caster.health = 120; tap.HandleDummy(0);
    assert(caster.casts.empty() && caster.health == 120);
    caster.health = 1000; caster.improved.amount = 20; caster.feed.amount = 50; tap.HandleDummy(0);
    assert(caster.casts.size() == 3 && caster.casts[0].amount == 144 && caster.casts[2].id == 32553 && caster.casts[2].amount == 72);
    tap.available.erase(85059); assert(!tap.Validate(&tap.info));
    AscensionFreePick::enabled = false; assert(tap.Validate(&tap.info));
    caster.casts.clear(); caster.health = 1000; caster.improved.amount = 0; caster.feed.amount = 0;
    tap.HandleDummy(0); assert(caster.health == 994 && caster.casts.size() == 1 && caster.casts[0].amount == 506 && !caster.casts[0].triggered);
    caster.player = false; assert(!tap.Load()); caster.player = true;
    AscensionFreePick::enabled = true;
    caster.casts.clear(); tap.target = nullptr; tap.HandleDummy(0); assert(caster.casts.empty());
    Penalty::Unit receiver; Penalty::AuraEffect penalty;
    for (int stacks = 0;stacks <= 5;++stacks)
    {
        penalty.amount = -10*stacks; receiver.effects = stacks ? Penalty::Unit::AuraEffectList{&penalty} : Penalty::Unit::AuraEffectList{};
        assert(std::abs(receiver.Healing(1000)-(1000-100*stacks))<.001f);
    }
    receiver.effects.clear(); assert(receiver.Healing(1000) == 1000);
}
