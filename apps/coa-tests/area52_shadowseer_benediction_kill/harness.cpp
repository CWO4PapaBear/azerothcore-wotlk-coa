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
struct Unit; using Player = Unit; using WorldObject = Unit; using Creature = Unit;
void RouteKill(Unit*, Unit*, uint32);
struct Unit
{
    bool player = true, honor = true, alive = true, isolated = false, receive = true;
    bool pet = false, totem = false; Unit* owner = nullptr;
    bool IsPet() const { return pet; } bool IsTotem() const { return totem; }
    Unit* GetOwner() const { return owner; }
    Unit* ToCreature() { return player ? nullptr : this; }
    Unit* GetCharmerOrOwnerPlayerOrPlayerItself() { return owner ? owner->ToPlayer() : ToPlayer(); }
    template<class... T> static void ProcSkillsAndAuras(Unit* actor, Unit* victim, uint32 flags, uint32, T...)
    { RouteKill(actor, victim, flags); }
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

struct Receiver
{
    Unit* owner;
    aura_area52_benediction area;
    aura_hero_paladin_benediction hero;
    unsigned awards = 0;
    int percent = 10;
    explicit Receiver(Unit* target) : owner(target) { }
    void Bind()
    {
        area.target = hero.target = owner;
        assert(area.Load());
        area.Register();
        hero.Register();
    }
};
Receiver* activeReceiver = nullptr;
void RouteKill(Unit* actor, Unit* victim, uint32 flags)
{
    if (!actor || !(flags & PROC_FLAG_KILL))
        return;
    ProcEventInfo event{actor, victim, flags};
    auto& receiver = *activeReceiver;
    if (!receiver.area.DoCheckProc.records[0].check(event) || !receiver.hero.DoCheckProc.records[0].check(event))
        return;
    receiver.area.OnProc.records[0].proc(event);
    Spell reward;
    reward.info.Id = 411112 + receiver.percent / 10;
    reward.m_caster = reward.unitTarget = receiver.owner;
    reward.damage = receiver.percent;
    reward.EffectAscensionRestoreBaseManaPct(0);
    ++receiver.awards;
}
constexpr uint32 PROC_FLAG_NONE = 0, PROC_FLAG_KILLED = 1, PROC_EX_NONE = 0;
struct Scripts
{
    unsigned petKills = 0;
    void OnPlayerCreatureKilledByPet(Player*, Creature*) { ++petKills; }
} scripts;
Scripts* sScriptMgr = &scripts;
void NativeKillRouting(Unit* killer, Unit* victim)
{
    unsigned attackType = 0;
    @OWNER_KILL@
    @KILLER@
}
int main()
{
    for (int percent : {10, 20, 30})
        for (unsigned kind = 0; kind < 8; ++kind)
        {
            Unit owner, victim, pet, foreign;
            victim.player = pet.player = false;
            pet.pet = true;
            pet.owner = &owner;
            Receiver receiver(&owner);
            receiver.percent = percent;
            receiver.Bind();
            activeReceiver = &receiver;
            clockMs = 0;
            Unit* killer = &owner;
            if (kind == 1) killer = &pet;
            if (kind == 2) { pet.pet = false; pet.totem = true; killer = &pet; }
            if (kind == 3) killer = &foreign;
            if (kind == 4) { pet.owner = &foreign; killer = &pet; }
            if (kind == 5) { pet.owner = nullptr; killer = &pet; }
            if (kind == 6) owner.honor = false;
            if (kind == 7) killer = &victim;
            NativeKillRouting(killer, &victim);
            unsigned expected = kind < 3;
            assert(receiver.awards == expected && owner.mana == expected * unsigned(percent));
            clockMs = 4999;
            NativeKillRouting(killer, &victim);
            assert(receiver.awards == expected);
            clockMs = 5000;
            NativeKillRouting(killer, &victim);
            assert(receiver.awards == expected * 2 && owner.mana == expected * 2 * unsigned(percent));
        }
}
