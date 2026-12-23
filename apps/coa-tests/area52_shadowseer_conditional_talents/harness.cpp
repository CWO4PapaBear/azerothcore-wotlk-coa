#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <vector>
using uint32 = std::uint32_t; using int32 = std::int32_t;
constexpr uint32 SPELL_ATTR6_IGNORE_CASTER_DAMAGE_MODIFIERS = 0x20000000, SPELLFAMILY_DEATHKNIGHT = 15;
constexpr uint32 UNIT_AURA_TYPE = 0, SPELL_AURA_ABILITY_PERIODIC_CRIT = 286;
constexpr uint32 SPELL_AURA_MOD_DAMAGE_FROM_CASTER = 271, SPELL_AURA_PERIODIC_DAMAGE = 3;
constexpr uint32 SPELL_AURA_OVERRIDE_CLASS_SCRIPTS = 112, SPELLFAMILY_PRIEST = 6;
constexpr uint32 SPELL_SCHOOL_MASK_SHADOW = 32, EFFECT_1 = 1;
constexpr uint32 AURA_STATE_HEALTHLESS_20_PERCENT = 1, AURA_STATE_HEALTHLESS_35_PERCENT = 2;
struct flag96
{
    uint32 v[3]{};
    flag96(uint32 a = 0, uint32 b = 0, uint32 c = 0) : v{a,b,c} { }
    uint32 operator[](unsigned i) const { return v[i]; }
    explicit operator bool() const { return v[0] || v[1] || v[2]; }
    flag96 operator&(flag96 const& other) const { return {v[0]&other.v[0],v[1]&other.v[1],v[2]&other.v[2]}; }
};
struct Unit; struct AuraEffect;
struct SpellInfo
{
    uint32 Id = 0, SpellFamilyName = 0, SchoolMask = 0;
    flag96 SpellFamilyFlags;
    uint32 AttributesEx6 = 0, SpellIconID = 0, root = 0; bool periodic = false, damaging = false;
    struct Effect { flag96 SpellClassMask; };
    std::array<Effect,3> Effects{};
    uint32 GetSchoolMask() const { return SchoolMask; }
    bool IsAffected(uint32,flag96 const&) const;
    bool ValidateAttribute6SpellDamageMods(Unit const*,AuraEffect const*,bool) const;
};
@AFFECTED@
struct Unit
{
    AuraEffect const* selected = nullptr;
    AuraEffect* GetAuraEffect(uint32,uint32,uint32,uint32);
    AuraEffect* GetAuraEffectOfRankedSpellOrTwin(uint32,int) { return nullptr; }
    bool area = true, swp = true; uint32 health = 1000, maximum = 1000, guid = 1, auraCaster = 1;
    Unit* ToPlayer() { return this; } Unit const* ToPlayer() const { return this; }
    uint32 GetGUID() const { return guid; }
    bool HasAuraState(uint32 state,SpellInfo const*,Unit const*) const
    { return state == AURA_STATE_HEALTHLESS_20_PERCENT ? health*100 < maximum*20 : health*100 < maximum*35; }
    bool HealthAbovePct(uint32 percent) const { return health*100 > maximum*percent; }
    AuraEffect const* GetAuraEffect(uint32,uint32,uint32,uint32,uint32,uint32 caster) const;
    float Conditional(AuraEffect const*,Unit*,SpellInfo const*);
};
using Player = Unit;
namespace AscensionFreePick { bool Applies(Unit const* player) { return player && player->area; } }
struct Base { Unit* owner; uint32 GetType() const { return UNIT_AURA_TYPE; } Unit* GetUnitOwner() const { return owner; } bool GetCastItemGUID() const { return false; } };
struct AuraEffect
{
    uint32 id = 0; int m_effIndex = 0; int32 amount = 0, misc = 0;
    SpellInfo info; SpellInfo const* m_spellInfo = &info; Base base{nullptr};
    SpellInfo const* GetSpellInfo() const { return m_spellInfo; }
    uint32 GetId() const { return id; } uint32 GetEffIndex() const { return m_effIndex; }
    uint32 GetAuraType() const { return SPELL_AURA_OVERRIDE_CLASS_SCRIPTS; }
    int32 GetMiscValue() const { return misc; } int32 GetAmount() const { return amount; }
    Base const* GetBase() const { return &base; } Unit* GetCaster() const { return base.owner; }
    uint32 GetCasterGUID() const { return base.owner ? base.owner->guid : 0; }
    bool IsAffectedOnSpell(SpellInfo const*) const;
};
namespace Area52TrickShots
{
    bool Owns(Unit*) { return false; } bool Focused(Unit*,SpellInfo const*) { return false; }
    bool Multi(Unit*,SpellInfo const*) { return false; }
}
namespace Area52HunterEpics
{
    bool BeastPeriodicPermission(AuraEffect const*,SpellInfo const*) { return false; }
    bool SpotPermission(AuraEffect const*,SpellInfo const*) { return false; }
}
namespace Area52BeastCleave { bool PermissionAffectsSpell(AuraEffect const*,SpellInfo const*) { return false; } }
namespace Area52WrathPetEffects { bool BloodshedAffectsSpell(AuraEffect const*,SpellInfo const*) { return false; } }
@AURA@
@VALIDATE@
AuraEffect marker;
AuraEffect const* Unit::GetAuraEffect(uint32,uint32,uint32,uint32,uint32,uint32 caster) const
{ return swp && auraCaster == caster ? &marker : nullptr; }
AuraEffect* Unit::GetAuraEffect(uint32,uint32,uint32 icon,uint32 slot)
{
    return selected && (selected->id == 47573 || selected->id == 47577 || selected->id == 47578) &&
        selected->m_effIndex == 1 && icon == 2848 && slot == 1 ? const_cast<AuraEffect*>(selected) : nullptr;
}
template<class A,class B> void AddPct(A& value,B percent) { value += value*percent/100; }
float Unit::Conditional(AuraEffect const* effect,Unit* victim,SpellInfo const* spellProto)
{
    selected = effect;
    if (!spellProto->ValidateAttribute6SpellDamageMods(this,effect,spellProto->periodic) ||
        !effect->IsAffectedOnSpell(spellProto)) return 1;
    float DoneTotalMod = 1;
    std::vector<AuraEffect const*> effects{effect}; auto i = effects.begin();
@EMBRACE@
    switch (effect->GetMiscValue())
    {
@DAMAGE@
@HEALTH@
@FAITH@
        default: break;
    }
@MINDFLAY@
    return DoneTotalMod;
}
std::map<uint32,SpellInfo> spells;
void RunDeath(uint32 id,int slot,uint32 family,int32 misc,int32 amount,uint32 a,uint32 b,uint32 c)
{
    Unit owner,victim; AuraEffect aura; aura.id = id; aura.m_effIndex = slot; aura.misc = misc;
    aura.amount = amount; aura.base.owner = &owner; aura.info.SpellFamilyName = family;
    aura.info.Effects[slot].SpellClassMask = {a,b,c};
    for (auto const& [source,spell] : spells)
        if (spell.damaging)
        for (uint32 hp : {199u,200u,201u,349u,350u,351u,1000u})
        {
            owner.health = hp; victim.health = hp;
            bool allowed = !(spell.AttributesEx6 & SPELL_ATTR6_IGNORE_CASTER_DAMAGE_MODIFIERS) ||
                (!spell.periodic && spell.SpellFamilyName == family);
            bool applies = allowed && (slot == 0 ? spell.root == 689 && hp <= 200 : (spell.SchoolMask&32) && hp <= 350);
            float expected = applies ? 1 + amount/100.f : 1;
            float actual = owner.Conditional(&aura,&victim,&spell);
            if (std::abs(actual-expected)>.00001f)
                std::fprintf(stderr,"Death talent%u slot%d spell%u health%u expected%.3f actual%.3f\n",id,slot,source,hp,expected,actual);
            assert(std::abs(actual-expected)<.00001f);
            owner.area = false;
            bool legacy = allowed && spell.IsAffected(family,aura.info.Effects[slot].SpellClassMask) &&
                (slot == 0 ? hp < 200 : hp < 350);
            assert(std::abs(owner.Conditional(&aura,&victim,&spell)-(legacy ? 1+amount/100.f : 1))<.00001f);
            owner.area = true;
        }
}
void RunFaith(uint32 id,int slot,uint32 family,int32 misc,int32 amount,uint32 a,uint32 b,uint32 c)
{
    Unit owner,victim; AuraEffect aura; aura.id = id; aura.m_effIndex = slot; aura.misc = misc;
    aura.amount = amount; aura.base.owner = &owner; aura.info.SpellFamilyName = family;
    aura.info.Effects[slot].SpellClassMask = {a,b,c};
    for (auto const& [source,spell] : spells)
        if (spell.damaging && (spell.root==8092 || spell.root==58381 || spell.root==49821 || spell.root==32379 || spell.root==589 || spell.root==686))
        for (bool own : {false,true})
        {
            victim.auraCaster = own ? owner.guid : 2;
            bool eligible = slot == 1 ? spell.root == 8092 || spell.root == 58381 || spell.root == 49821 : spell.root == 32379;
            float expected = own && eligible ? 1 + amount/100.f : 1;
            float actual = owner.Conditional(&aura,&victim,&spells.at(source));
            if (std::abs(actual-expected)>.00001f)
                std::fprintf(stderr,"Faith talent%u slot%d spell%u own%d expected%.3f actual%.3f\n",id,slot,source,own,expected,actual);
            assert(std::abs(actual-expected)<.00001f);
            owner.area = false;
            float legacy = own && slot==1 && eligible ? 1+amount/100.f : 1;
            if (own && slot==1 && spell.root==58381) legacy *= 1+amount/100.f;
            assert(std::abs(owner.Conditional(&aura,&victim,&spell)-legacy)<.00001f);
            owner.area = true;
            victim.swp = false; assert(owner.Conditional(&aura,&victim,&spells.at(source))==1); victim.swp = true;
        }
}
int main()
{
@SETUP@
@CASES@
}
