#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <vector>
#include <cstdio>

using uint32 = std::uint32_t;
constexpr unsigned EFFECT_2 = 2;
constexpr unsigned SPELL_EFFECT_TRIGGER_MISSILE = 32;
constexpr unsigned SPELL_ATTR0_CU_SHARE_DAMAGE = 1;
constexpr unsigned GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR = 1;
constexpr unsigned ALLSPELLHOOK_ON_CAST = 2;
constexpr unsigned TRIGGERED_FULL_MASK = 3;
namespace AscensionFreePick { bool active = true; bool Enabled() { return active; } }
struct SpellEffectInfo { unsigned Effect = 0, TriggerSpell = 0; };
struct SpellInfo { unsigned Id = 0, StackAmount = 10, AttributesCu = 0; std::array<SpellEffectInfo, 3> Effects{}; };
struct Aura { unsigned stack = 0; SpellInfo info; unsigned GetStackAmount() { return stack; }
    SpellInfo const* GetSpellInfo() { return &info; } };
struct SpellCastTargets { bool dst = true; int location = 42;
    bool HasDst() { return dst; } int const* GetDstPos() { return &location; }
    void SetDst(int value) { location = value; } };
struct Spell { SpellCastTargets m_targets; };
struct Unit { bool player = true; std::map<unsigned, Aura> auras; std::vector<unsigned> casts;
    Unit* ToPlayer() { return player ? this : nullptr; }
    bool IsPlayer() { return player; } bool HasAura(unsigned id) { return auras.contains(id); }
    Aura* GetAura(unsigned id) { auto i = auras.find(id); return i == auras.end() ? nullptr : &i->second; }
    void CastSpell(SpellCastTargets targets, SpellInfo const* info, void*, unsigned) {
        assert(targets.location == 42); casts.push_back(info->Id);
    }
};
struct Manager { SpellInfo info; SpellInfo const* GetSpellInfo(unsigned id) { info.Id = id; return &info; } } manager;
auto sSpellMgr = &manager;
struct GlobalScript { GlobalScript(char const*, std::initializer_list<unsigned>) {}
    virtual void OnLoadSpellCustomAttr(SpellInfo*) {} };
struct AllSpellScript { AllSpellScript(char const*, std::initializer_list<unsigned>) {}
    virtual void OnSpellCast(Spell*, Unit*, SpellInfo const*, bool) {} };
namespace Area52Shadowseer { bool MetadataEnabled = true; }
namespace Area52MysticRealm { bool UsesFreePickEngine() { return AscensionFreePick::active; } }
namespace AscensionMysticEnchant { bool enabled = true; bool GrantsActive(Unit*, unsigned) { return enabled; } }
PRODUCTION
int main()
{
    shadowfury_shadow_crash_metadata metadata;
    shadowfury_shadow_crash handler;
    std::array<std::array<unsigned, 2>, 5> records = {{SHADOWFURY_RECORDS}};
    for (auto const& record : records)
    {
        SpellInfo info; info.Id = record[0]; info.Effects[2] = {32, record[1]};
        assert(record[1] == TalentShadowCrash);
        metadata.OnLoadSpellCustomAttr(&info);
        assert(info.Effects[2].Effect == 0 && info.Effects[2].TriggerSpell == TalentShadowCrash);
        Spell cast; Unit caster;
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.empty());
        caster.auras[TalentPureShadow].stack = 1;
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.empty());
        for (unsigned stack = 1; stack < 10; ++stack)
        {
            caster.auras[TalentPureShadowStacks].stack = stack;
            handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.empty());
        }
        caster.auras[TalentPureShadowStacks].stack = 10;
        AscensionMysticEnchant::enabled = false;
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.empty());
        AscensionMysticEnchant::enabled = true;
        handler.OnSpellCast(&cast, &caster, &info, false);
        assert(caster.casts == std::vector<unsigned>{TalentShadowCrash});
        cast.m_targets.dst = false;
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.size() == 1);
        cast.m_targets.dst = true; caster.player = false;
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.size() == 1);
        caster.player = true; caster.auras.erase(TalentPureShadow);
        handler.OnSpellCast(&cast, &caster, &info, false); assert(caster.casts.size() == 1);
    }
    AscensionFreePick::active = false; Area52Shadowseer::MetadataEnabled = false;
    SpellInfo other; other.Id = 30283; other.Effects[2] = {32, TalentShadowCrash};
    metadata.OnLoadSpellCustomAttr(&other); assert(other.Effects[2].Effect == 32);
    AscensionFreePick::active = true; Area52Shadowseer::MetadataEnabled = true;
    other.Id = 1; metadata.OnLoadSpellCustomAttr(&other); assert(other.Effects[2].Effect == 32);
    SpellInfo legacy; legacy.Effects[2] = {32, ShadowCrashMissile};
    metadata.OnLoadSpellCustomAttr(&legacy); assert(legacy.Effects[2].Effect == 0);
    Unit caster; Spell cast; caster.auras[ScrollShadowCrashEnchant].stack = 1;
    caster.auras[ScrollPureShadow].stack = 10;
    handler.OnSpellCast(&cast, &caster, &legacy, false);
    assert(caster.casts == std::vector<unsigned>{ScrollShadowCrash});
    for (unsigned id : {ScrollShadowCrash, TalentShadowCrash})
    {
        SpellInfo damage; damage.Id = id; metadata.OnLoadSpellCustomAttr(&damage);
        assert(damage.AttributesCu & SPELL_ATTR0_CU_SHARE_DAMAGE);
    }
    std::puts("PASS all five actual Shadowfury ranks: no enchant, missing/partial/full stacks, single destination cast, nonplayer, no destination, removal, realm isolation and legacy scroll.");
    std::puts("LIMIT spell/Unit dispatch adapters execute production metadata and OnSpellCast; area damage resolution is a separate gate.");
}
