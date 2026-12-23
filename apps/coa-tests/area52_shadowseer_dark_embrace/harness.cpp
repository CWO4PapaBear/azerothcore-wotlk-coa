#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <cstdio>
using uint32 = std::uint32_t;
using uint8 = std::uint8_t;
using int32 = std::int32_t;
using SpellFamilyNames = unsigned;
constexpr unsigned SPELLFAMILY_WARLOCK = 5, SPELLFAMILY_MAGE = 3, SPELLFAMILY_PRIEST = 6;
constexpr unsigned WARLOCK_INCINERATE_FLAG_1 = 0x40, MAGE_FLAMESTRIKE_FLAG = 4;
constexpr unsigned WARLOCK_CONFLAGRATE_FLAG_1 = 0x800000, PRIEST_HOLY_FIRE_FLAG = 0x100000;
struct ObjectGuid {
    unsigned value;
    ObjectGuid(unsigned v = 0) : value(v) {}
    explicit operator bool() const { return value != 0; }
    bool operator==(ObjectGuid const&) const = default;
    static ObjectGuid Empty;
};
ObjectGuid ObjectGuid::Empty;
struct SpellInfo { unsigned SpellFamilyName = 5; std::array<unsigned, 3> SpellFamilyFlags{}; };
struct Aura { SpellInfo info; ObjectGuid caster;
    SpellInfo const* GetSpellInfo() const { return &info; }
    ObjectGuid GetCasterGUID() const { return caster; } };
struct AuraApplication { Aura aura; Aura const* GetBase() const { return &aura; } };
struct AuraEffect { int amount; int GetAmount() const { return amount; } };
struct Unit {
    ObjectGuid guid = 7;
    std::map<unsigned, AuraApplication*> auras;
    AuraEffect effect{2}; bool equipped = true;
    auto const& GetAppliedAuras() const { return auras; }
    AuraEffect const* GetAuraEffect(unsigned id, unsigned index) const {
        return equipped && id == 966092 && index == 1 ? &effect : nullptr;
    }
    ObjectGuid GetGUID() const { return guid; }
};
PRODUCTION
int main()
{
    Unit owner, victim;
    AuraApplication corruption; corruption.aura.caster = owner.guid;
    corruption.aura.info.SpellFamilyName = 5; corruption.aura.info.SpellFamilyFlags[0] = 2;
    victim.auras[172] = &corruption;
    for (auto const& row : TARGET_AURA_BONUSES)
    {
        if (row.Aura != 966092) continue;
        SpellInfo damage; damage.SpellFamilyName = row.Family; damage.SpellFamilyFlags[row.FlagIndex] = row.Flag;
        for (int copies = 1; copies <= 3; ++copies)
        {
            owner.effect.amount = copies * 2;
            assert(TargetAuraBonusPct(&victim, &owner, &damage, false) == copies * 2);
        }
        assert(TargetAuraBonusPct(&victim, &owner, &damage, true) == 0);
        owner.equipped = false; assert(TargetAuraBonusPct(&victim, &owner, &damage, false) == 0);
        owner.equipped = true; corruption.aura.caster = 8;
        assert(TargetAuraBonusPct(&victim, &owner, &damage, false) == 0); corruption.aura.caster = owner.guid;
        victim.auras.clear(); assert(TargetAuraBonusPct(&victim, &owner, &damage, false) == 0);
        victim.auras[172] = &corruption; damage.SpellFamilyFlags = {};
        assert(TargetAuraBonusPct(&victim, &owner, &damage, false) == 0);
    }
    SpellInfo unrelated; unrelated.SpellFamilyName = 3;
    assert(TargetAuraBonusPct(&victim, &owner, &unrelated, false) == 0);
    assert(TargetAuraBonusPct(nullptr, &owner, &unrelated, false) == 0);
    assert(TargetAuraBonusPct(&victim, nullptr, &unrelated, false) == 0);
    assert(TargetAuraBonusPct(&victim, &owner, nullptr, false) == 0);
    std::puts("PASS actual Dark Embrace conditional handler and four exact family masks:1/2/3copies, own Corruption, wrong caster, no aura, unrelated spell, periodic exclusion, unequip and null arguments. Aura stack calculation and full damage engine are separate gates.");
}
