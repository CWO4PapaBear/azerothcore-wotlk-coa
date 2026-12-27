#include "Area52DependencyRules.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <set>
using uint8 = std::uint8_t;
using uint32 = std::uint32_t;
using int32 = std::int32_t;
using int64 = std::int64_t;
constexpr uint32 PROC_FLAG_DONE_PERIODIC = 262144;
constexpr uint32 PROC_HIT_CRITICAL = 2;
constexpr uint32 FORM_MOONKIN = 31;
constexpr uint32 SPELLVALUE_BASE_POINT1 = 1;
struct SpellInfo
{
    uint32 Id = 0, SpellFamilyName = 5, rank = 1;
    SpellInfo const* first = nullptr;
    SpellInfo const* GetFirstRankSpell() const { return first ? first : this; }
    uint8 GetRank() const { return rank; }
};
struct Player { bool applies = true; };
struct AuraEffect { int32 GetAmount() const { return 100; } };
struct Unit
{
    Player* player = nullptr;
    Player* controller = nullptr;
    std::set<uint32> auras;
    uint32 casts = 0, last = 0;
    int32 mana = 0;
    Player* ToPlayer() { return player; }
    Player* GetCharmerOrOwnerPlayerOrPlayerItself() { return player ? player : controller; }
    bool HasAura(uint32 id) const { return auras.count(id); }
    uint32 GetShapeshiftForm() const { return 0; }
    void CastCustomSpell(uint32 id, uint32 op, int32 value, Unit* target, bool triggered,
        void*, AuraEffect const*)
    {
        assert(op == SPELLVALUE_BASE_POINT1 && target == this && triggered);
        ++casts; last = id; mana = value;
    }
    void CastSpell(Unit*, uint32 id, bool, void*, AuraEffect const*) { ++casts; last = id; }
};
namespace AscensionFreePick { bool Applies(Player const* p) { return p && p->applies; } }
struct Damage { uint32 GetDamage() const { return 1; } };
struct ProcEventInfo
{
    SpellInfo const* info = nullptr;
    uint32 flags = 0;
    Unit* actor = nullptr;
    SpellInfo const* GetSpellInfo() const { return info; }
    uint32 GetTypeMask() const { return flags; }
    uint32 GetSchoolMask() const { return 32; }
    uint32 GetHitMask() const { return 1; }
    Damage* GetDamageInfo() const { return nullptr; }
    Unit* GetActor() const { return actor; }
};
struct Hook { void operator+=(int) { } };
struct AuraScript
{
    Unit* owner = nullptr;
    SpellInfo const* info = nullptr;
    bool prevented = false, valid = true;
    Hook DoCheckProc, OnEffectProc;
    virtual bool Load() { return true; }
    virtual bool Validate(SpellInfo const*) { return true; }
    virtual void Register() { }
    bool ValidateSpellInfo(std::initializer_list<uint32> ids)
    { assert(ids.size() == 5); return valid; }
    Unit* GetUnitOwner() const { return owner; }
    Unit* GetTarget() const { return owner; }
    SpellInfo const* GetSpellInfo() const { return info; }
    void PreventDefaultAction() { prevented = true; }
};
#define PrepareAuraScript(...)
#define AuraCheckProcFn(...) 0
#define AuraEffectProcFn(...) 0
bool roll_chance_i(int32 amount) { return amount == 100; }
@PROC@
struct Spell
{
    Unit* caster = nullptr;
    SpellInfo const* info = nullptr;
    bool triggered = false;
    std::map<uint32, uint32> values;
    bool IsTriggered() const { return triggered; }
    Unit* GetCaster() const { return caster; }
    SpellInfo const* GetSpellInfo() const { return info; }
    void SetScriptValue(uint32 id, uint32 value) { values[id] = value; }
    uint32 GetScriptValue(uint32 id) const { auto it = values.find(id); return it == values.end() ? 0 : it->second; }
};
struct TargetInfo { int32 damage = 0; };
struct CastBase
{
    virtual void OnSpellPrepare(Spell*, Unit*, SpellInfo const*) { }
    virtual void OnSpellCalculatedTarget(Spell*, Unit*, TargetInfo&) { }
};
struct CastHooks : CastBase
{
@PREPARE@
@DAMAGE@
};
int main()
{
    Player player;
    Unit owner; owner.player = &player;
    SpellInfo first{18094}, second{18095}; second.rank = 2; second.first = &first;
    spell_area52_dependency_proc proc; proc.owner = &owner; proc.info = &first;
    assert(proc.Load() && proc.Validate(&first)); proc.valid = false; assert(!proc.Validate(&first));
    player.applies = false; assert(!proc.Load()); player.applies = true;
    owner.player = nullptr; assert(!proc.Load()); owner.player = &player;
    ProcEventInfo event; event.actor = &owner;
    for (auto* talent : {&first, &second})
    {
        proc.info = talent;
        for (uint32 root : {172u, 689u, 1120u, 47897u, 47960u})
        {
            SpellInfo source{root}, high{900000 + root}; high.first = &source;
            for (auto* rank : {&source, &high})
            {
                event.info = rank;
                for (uint32 flags : {65536u, 262144u})
                {
                    event.flags = flags; assert(proc.CheckProc(event));
                    uint32 before = owner.casts; proc.prevented = false; proc.Handle(nullptr, event);
                    assert(proc.prevented && owner.casts == before + 1 && owner.last == 17941);
                    assert(owner.mana == -25 * int32(talent->rank));
                }
            }
        }
        for (uint32 root : {686u, 348u, 8092u, 977714u})
        { SpellInfo other{root}; event.info = &other; assert(!proc.CheckProc(event)); }
        event.info = nullptr; assert(!proc.CheckProc(event));
    }
    CastHooks hooks;
    SpellInfo bolt{686}, seed{27243}, unrelated{172};
    Unit npc, controlled, enemy; Player enemyPlayer; enemy.player = &enemyPlayer;
    controlled.controller = &enemyPlayer;
    for (SpellInfo const* info : {&bolt, &seed, &unrelated})
    {
        Spell cast; cast.caster = &owner; cast.info = info;
        owner.auras = {17941}; hooks.OnSpellPrepare(&cast, &owner, info); owner.auras.clear();
        for (Unit* target : {&npc, &controlled, &enemy})
        {
            TargetInfo hit{1000}; hooks.OnSpellCalculatedTarget(&cast, target, hit);
            assert(hit.damage == (info->Id == 686 ? (target == &npc ? 1200 : 750) : 1000));
        }
        TargetInfo zero{0}; hooks.OnSpellCalculatedTarget(&cast, &npc, zero); assert(zero.damage == 0);
        TargetInfo negative{-1}; hooks.OnSpellCalculatedTarget(&cast, &npc, negative); assert(negative.damage == -1);
        cast.values.clear(); cast.triggered = true; owner.auras = {17941};
        hooks.OnSpellPrepare(&cast, &owner, info); assert(cast.GetScriptValue(18094) == 0);
        cast.triggered = false; player.applies = false; hooks.OnSpellPrepare(&cast, &owner, info);
        assert(cast.GetScriptValue(18094) == 0); player.applies = true;
        owner.auras.clear(); hooks.OnSpellPrepare(&cast, &owner, info); assert(cast.GetScriptValue(18094) == 0);
    }
    for (uint32 root : {686u, 29722u, 172u, 27243u})
    {
        SpellInfo base{root}, higher{900000 + root}; higher.first = &base;
        for (SpellInfo const* info : {&base, &higher})
        {
            Spell cast; cast.caster = &owner; cast.info = info;
            owner.auras = {34936}; hooks.OnSpellPrepare(&cast, &owner, info);
            owner.auras.clear();
            assert(cast.GetScriptValue(34935) == (root == 686 || root == 29722));
            for (Unit* target : {&npc, &controlled, &enemy})
            {
                TargetInfo hit{1000}; hooks.OnSpellCalculatedTarget(&cast, target, hit);
                assert(hit.damage == ((root == 686 || root == 29722) ?
                    (target == &npc ? 1100 : 800) : 1000));
            }
            for (int32 amount : {0, -1})
            {
                TargetInfo hit{amount}; hooks.OnSpellCalculatedTarget(&cast, &npc, hit);
                assert(hit.damage == amount);
            }
            cast.values.clear(); cast.triggered = true; owner.auras = {34936};
            hooks.OnSpellPrepare(&cast, &owner, info); assert(cast.GetScriptValue(34935) == 0);
            cast.triggered = false; player.applies = false;
            hooks.OnSpellPrepare(&cast, &owner, info); assert(cast.GetScriptValue(34935) == 0);
            player.applies = true; owner.auras.clear();
            hooks.OnSpellPrepare(&cast, &owner, info); assert(cast.GetScriptValue(34935) == 0);
        }
    }

}
