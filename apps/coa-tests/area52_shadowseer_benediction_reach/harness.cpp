#include "AscensionWhiteWalkerSupportRules.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <functional>
#include <vector>
#include <initializer_list>
#include <list>
#include <set>
#include <unordered_set>
using uint32 = std::uint32_t;
constexpr uint32 PROC_FLAG_KILL = 2, POWER_MANA = 0, UNIT_STATE_ISOLATED = 1;
constexpr uint32 SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED = 1;
constexpr uint32 SPELL_EFFECT_HANDLE_HIT_TARGET = 1;
constexpr float REACH_CAPSTONE_YARDS = 20;
constexpr unsigned EFFECT_0 = 0, EFFECT_1 = 1, TARGET_UNIT_CASTER_AREA_PARTY = 20;
bool Area52Enabled = true;
uint32 clockMs = 0;
uint32 getMSTime() { return clockMs; }
uint32 getMSTimeDiff(uint32 previous, uint32 current) { return current - previous; }
template<class A, class B> A CalculatePct(A value, B percent) { return value * percent / 100; }
struct ObjectGuid
{
    using LowType = uint32;
    uint32 value = 0;
    uint32 GetCounter() const { return value; }
};
struct Unit; using Player = Unit; using WorldObject = Unit;
struct Unit
{
    bool player = true, honor = true, alive = true, isolated = false, receive = true;
    uint32 mana = 0, maximum = 1000, base = 100, immune = 0, gains = 0;
    float x = 0;
    ObjectGuid guid;
    std::set<uint32> auras;
    Player* ToPlayer() { return player ? this : nullptr; }
    Unit* ToUnit() { return this; }
    bool IsAlive() const { return alive; } bool IsPlayer() const { return player; }
    bool isHonorOrXPTarget(Unit*) const { return honor; }
    bool HasAura(uint32 id) const { return auras.contains(id); }
    uint32 GetPower(uint32) const { return mana; }
    uint32 GetMaxPower(uint32) const { return maximum; }
    ObjectGuid GetGUID() const { return guid; }
    bool IsWithinDist(Unit const* other, float range) const { return std::abs(x - other->x) <= range; }
    bool HasUnitState(uint32) const { return isolated; }
    bool CanReceivePowerFromSpell(uint32) const { return receive; }
    uint32 GetCreateMana() const { return base; }
    void SendSpellDamageImmune(Unit* target, uint32) { ++target->immune; }
    void EnergizeBySpell(Unit* target, uint32, uint32 gain, uint32)
    { ++target->gains; target->mana = std::min(target->maximum, target->mana + gain); }
};
struct ProcEventInfo
{
    Unit* actor = nullptr; Unit* victim = nullptr; uint32 flags = PROC_FLAG_KILL;
    Unit* GetActor() const { return actor; } Unit* GetActionTarget() const { return victim; }
    Unit* GetProcTarget() const { return victim; } uint32 GetTypeMask() const { return flags; }
};
struct HookRecord
{
    std::function<bool(ProcEventInfo&)> check;
    std::function<void(ProcEventInfo&)> proc;
    std::function<void(std::list<WorldObject*>&)> targets;
    unsigned effect = 0, target = 0;
};
struct Hook
{
    std::vector<HookRecord> records;
    void operator+=(HookRecord record) { records.push_back(record); }
};
template<class T> HookRecord MakeCheck(T* owner, bool(T::*method)(ProcEventInfo&))
{
    HookRecord record;
    record.check = [owner, method](ProcEventInfo& event) { return (owner->*method)(event); };
    return record;
}
template<class T> HookRecord MakeProc(T* owner, void(T::*method)(ProcEventInfo&))
{
    HookRecord record;
    record.proc = [owner, method](ProcEventInfo& event) { (owner->*method)(event); };
    return record;
}
template<class T> HookRecord MakeTargets(T* owner, void(T::*method)(std::list<WorldObject*>&),
    unsigned effect, unsigned target)
{
    HookRecord record;
    record.targets = [owner, method](std::list<WorldObject*>& targets) { (owner->*method)(targets); };
    record.effect = effect;
    record.target = target;
    return record;
}
struct AuraScript
{
    Unit* target = nullptr; Hook DoCheckProc, OnProc;
    virtual bool Load() { return true; } virtual void Register() { }
    Unit* GetTarget() const { return target; }
};
struct SpellScript
{
    Unit* caster = nullptr; Hook OnObjectAreaTargetSelect;
    virtual bool Load() { return true; } virtual void Register() { }
    Unit* GetCaster() const { return caster; }
};
#define PrepareAuraScript(...)
#define PrepareSpellScript(...)
#define AuraCheckProcFn(method) MakeCheck(this, &method)
#define AuraProcFn(method) MakeProc(this, &method)
#define SpellObjectAreaTargetSelectFn(method, effect, target) MakeTargets(this, &method, effect, target)
@CLASSES@
using SpellEffIndex = int;
struct SpellInfo
{
    uint32 Id = 411113;
    bool temporary = false;
    bool HasAttribute(uint32) const { return temporary; }
};
struct Spell
{
    uint32 effectHandleMode = SPELL_EFFECT_HANDLE_HIT_TARGET;
    Unit* unitTarget = nullptr; Unit* m_caster = nullptr;
    SpellInfo info; SpellInfo const* m_spellInfo = &info;
    int damage = 10;
    SpellInfo const* GetSpellInfo() const { return m_spellInfo; }
    void EffectAscensionRestoreBaseManaPct(SpellEffIndex);
};
@ENERGY@
int main()
{
    {
        Unit owner, victim, foreign;
        aura_area52_benediction selected;
        aura_hero_paladin_benediction hero;
        selected.target = hero.target = &owner;
        selected.Register();
        hero.Register();
        assert(selected.DoCheckProc.records.size() == 1 && selected.OnProc.records.size() == 1);
        assert(hero.DoCheckProc.records.size() == 1);
        ProcEventInfo event{&owner, &victim};
        clockMs = 0;
        assert(selected.Load() && selected.DoCheckProc.records[0].check(event) &&
            hero.DoCheckProc.records[0].check(event));
        selected.OnProc.records[0].proc(event);
        clockMs = 4999;
        assert(!selected.DoCheckProc.records[0].check(event));
        clockMs = 5000;
        assert(selected.DoCheckProc.records[0].check(event));
        event.actor = &foreign;
        assert(!selected.DoCheckProc.records[0].check(event));
        event.actor = &owner;
        owner.honor = false;
        assert(!selected.DoCheckProc.records[0].check(event) && !hero.DoCheckProc.records[0].check(event));
        owner.honor = true;
        spell_area52_benediction_party party;
        party.caster = &owner;
        party.Register();
        assert(party.OnObjectAreaTargetSelect.records.size() == 2);
        auto const& mana = party.OnObjectAreaTargetSelect.records[0];
        auto const& cooldown = party.OnObjectAreaTargetSelect.records[1];
        assert(mana.effect == 0 && cooldown.effect == 1 && mana.target == 20 && cooldown.target == 20);
        owner.guid = {1};
        victim.guid = {2};
        victim.mana = 499;
        std::list<WorldObject*> targets{&owner, &victim};
        mana.targets(targets);
        assert(targets.size() == 1 && targets.front() == &victim);
        victim.mana = 900;
        std::list<WorldObject*> cooldownTargets{&owner, &victim};
        cooldown.targets(cooldownTargets);
        assert(cooldownTargets == targets);
        clockMs = 0;
    }

    Unit player, victim, foreign;
    ProcEventInfo event{&player, &victim};
    aura_area52_benediction aura; aura.target = &player;
    aura_hero_paladin_benediction hero; hero.target = &player;
    assert(aura.Load() && aura.CheckProc(event) && hero.CheckProc(event));
    aura.Proc(event);
    clockMs = 4999; assert(!aura.CheckProc(event)); clockMs = 5000; assert(aura.CheckProc(event));
    aura._lastProc = 0xfffffff0u; clockMs = aura._lastProc + 4999u; assert(!aura.CheckProc(event));
    ++clockMs; assert(aura.CheckProc(event));
    aura._hasProc = false; event.actor = &foreign; assert(!aura.CheckProc(event)); event.actor = &player;
    player.honor = false; assert(!aura.CheckProc(event) && !hero.CheckProc(event)); player.honor = true;
    event.flags = 65536; assert(!aura.CheckProc(event)); event.flags = PROC_FLAG_KILL;
    event.victim = nullptr; assert(!aura.CheckProc(event) && !hero.CheckProc(event)); event.victim = &victim;
    Area52Enabled = false; assert(!aura.Load()); Area52Enabled = true;
    for (uint32 mana : {0u, 499u, 500u, 501u, 1000u})
    {
        Unit eligible, dead, noMana, cooldown, full;
        eligible.guid = {1}; eligible.mana = mana;
        dead.guid = {2}; dead.alive = false;
        noMana.guid = {3}; noMana.maximum = 0;
        cooldown.guid = {4}; cooldown.auras = {811116};
        full.guid = {5}; full.mana = 1000;
        player.guid = {6};
        spell_area52_benediction_party party; party.caster = &player;
        std::list<WorldObject*> targets{&player, &eligible, &dead, &noMana, &cooldown, &full};
        party.SelectManaTargets(targets);
        assert(targets.size() == uint32(mana < 500));
        std::list<WorldObject*> secondary{&full, &eligible, &player, &dead};
        party.SelectCooldownTargets(secondary);
        assert(secondary.size() == targets.size());
        if (!targets.empty()) assert(targets.front() == &eligible && secondary.front() == &eligible);
    }
    for (uint32 base : {0u, 100u, 1000u})
        for (int percent : {2, 10, 20, 30})
        {
            Unit target; target.base = base; target.maximum = 10000;
            Spell cast; cast.m_caster = &player; cast.unitTarget = &target; cast.damage = percent;
            cast.EffectAscensionRestoreBaseManaPct(0);
            assert(target.mana == base * uint32(percent) / 100 && target.gains == uint32(base != 0));
            target = {}; target.base = base; target.mana = 999; cast.EffectAscensionRestoreBaseManaPct(0);
            assert(target.mana == std::min(1000u, 999u + base * uint32(percent) / 100));
            for (int mode : {0, 1, 2, 3})
            {
                target = {}; target.alive = mode != 0; target.isolated = mode == 1;
                target.receive = mode != 2; cast.damage = mode == 3 ? 0 : percent;
                cast.EffectAscensionRestoreBaseManaPct(0);
                assert(target.mana == 0 && target.gains == 0);
            }
        }
    aura_hero_priest_reach_capstone reach; reach.target = &player; player.x = 0;
    event.victim = &victim;
    for (float range : {0.f, 19.99f, 20.f, 20.01f, 100.f})
    { victim.x = range; assert(reach.CheckProc(event) == (range > 20)); }
    event.victim = &player; assert(!reach.CheckProc(event)); event.victim = nullptr; assert(!reach.CheckProc(event));
}
