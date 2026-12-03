#ifndef AREA52_ARCANE_BLAST_H
#define AREA52_ARCANE_BLAST_H

#include "AscensionFreePick.h"
#include "AscensionSummonedEffects.h"
#include "Player.h"
#include "Spell.h"
#include "SpellAuraEffects.h"
#include "SpellAuras.h"
#include "SpellMgr.h"
#include <algorithm>
#include <unordered_set>

namespace Area52ArcaneBlast
{
constexpr uint32 SnapshotKey = 36032;

inline bool HasDamage(SpellInfo const* spell, Unit* caster, std::unordered_set<uint32>& visited)
{
    if (!spell || visited.size() >= 32 || !visited.insert(spell->Id).second)
        return false;

    for (SpellEffectInfo const& effect : spell->Effects)
    {
        if (!effect.Effect)
            continue;
        switch (effect.Effect)
        {
            case SPELL_EFFECT_SCHOOL_DAMAGE:
            case SPELL_EFFECT_ENVIRONMENTAL_DAMAGE:
            case SPELL_EFFECT_HEALTH_LEECH:
            case SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL:
            case SPELL_EFFECT_WEAPON_PERCENT_DAMAGE:
            case SPELL_EFFECT_WEAPON_DAMAGE:
            case SPELL_EFFECT_NORMALIZED_WEAPON_DMG:
                return true;
            default:
                break;
        }

        if (effect.ApplyAuraName == SPELL_AURA_PERIODIC_DAMAGE ||
            effect.ApplyAuraName == SPELL_AURA_PERIODIC_DAMAGE_PERCENT ||
            effect.ApplyAuraName == SPELL_AURA_PERIODIC_LEECH)
            return true;

        if (effect.Effect && effect.TriggerSpell &&
            HasDamage(sSpellMgr->GetSpellInfo(effect.TriggerSpell), caster, visited))
            return true;

        if (effect.Effect == SPELL_EFFECT_DUMMY && sSpellMgr->GetFirstSpellInChain(spell->Id) == 50286)
            if (HasDamage(sSpellMgr->GetSpellInfo(uint32(effect.CalcValue(caster))), caster, visited))
                return true;

        if (effect.Effect == SPELL_EFFECT_SUMMON)
            if (auto const* summon = AscensionSummonedEffects::Find(spell->Id, uint32(effect.MiscValue), false))
                if (HasDamage(sSpellMgr->GetSpellInfo(summon->Payload), caster, visited))
                    return true;
    }
    return false;
}

inline bool HasDamage(SpellInfo const* spell, Unit* caster)
{
    std::unordered_set<uint32> visited;
    return HasDamage(spell, caster, visited);
}

inline bool Consumes(Player* player, Spell const* cast, SpellInfo const* spell)
{
    return AscensionFreePick::Applies(player) && cast && cast->GetCaster() == player &&
        !cast->IsTriggered() && spell && (spell->GetSchoolMask() & SPELL_SCHOOL_MASK_ARCANE) &&
        !player->MatchesSpellInteraction(spell->Id, 30451) && HasDamage(spell, player);
}

inline uint32 CurrentPercent(Unit* caster)
{
    if (AuraEffect const* effect = caster ? caster->GetAuraEffect(36032, EFFECT_0) : nullptr)
        return uint32(std::max(0, effect->GetAmount()));
    return 0;
}

inline void CaptureCast(Spell* cast, Player* player)
{
    if (Consumes(player, cast, cast ? cast->GetSpellInfo() : nullptr))
        cast->SetScriptValue(SnapshotKey, uint64(CurrentPercent(player)) + 1);
}

inline void CaptureSummon(Spell const* cast, Unit* summon, uint32 helper)
{
    uint64 const encoded = cast ? cast->GetScriptValue(SnapshotKey) : 0;
    if (encoded && summon && helper)
        if (Aura* aura = summon->GetAura(helper))
            aura->SetScriptValue(SnapshotKey, encoded);
}

inline void CaptureAura(Aura* aura, Unit* caster, uint64 inherited)
{
    if (!aura || !caster || !AscensionFreePick::Applies(caster->ToPlayer()))
        return;
    SpellInfo const* spell = aura->GetSpellInfo();
    if (!spell->HasAura(SPELL_AURA_PERIODIC_TRIGGER_SPELL) &&
        !spell->HasAura(SPELL_AURA_PERIODIC_TRIGGER_SPELL_WITH_VALUE) &&
        !spell->HasAura(SPELL_AURA_PERIODIC_DAMAGE) && !spell->HasAura(SPELL_AURA_PERIODIC_LEECH))
        return;

    SpellInfo const* parent = spell;
    if (auto const* summon = AscensionSummonedEffects::FindByHelper(spell->Id, AscensionSummonedEffects::Behaviour::Tick, false))
        parent = sSpellMgr->GetSpellInfo(summon->SummonSpell);
    if (!parent || !(parent->GetSchoolMask() & SPELL_SCHOOL_MASK_ARCANE) || !HasDamage(parent, caster))
        return;

    uint64 const encoded = inherited ? inherited : uint64(CurrentPercent(caster)) + 1;
    aura->SetScriptValue(SnapshotKey, encoded);
    if (aura->GetType() == UNIT_AURA_TYPE)
        for (uint8 index = 0; index < MAX_SPELL_EFFECTS; ++index)
            if (AuraEffect* effect = aura->GetEffect(index))
                if (effect->GetAuraType() == SPELL_AURA_PERIODIC_DAMAGE || effect->GetAuraType() == SPELL_AURA_PERIODIC_LEECH)
                {
                    float const multiplier = caster->SpellPctDamageModsDone(aura->GetUnitOwner(), spell, DOT) *
                        (100.0f + float(encoded - 1)) / (100.0f + float(CurrentPercent(caster)));
                    if (effect->GetPctMods() != multiplier)
                    {
                        effect->SetPctMods(multiplier);
                        effect->RecalculateAmount(caster);
                    }
                }
}

inline float DamageMultiplier(Spell const* cast, Unit* caster, Unit* target, SpellInfo const* spell)
{
    uint64 const encoded = cast ? cast->GetScriptValue(SnapshotKey) : 0;
    if (!encoded || !caster || !AscensionFreePick::Applies(caster->ToPlayer()) ||
        !spell || !(spell->GetSchoolMask() & SPELL_SCHOOL_MASK_ARCANE))
        return 0.0f;
    return caster->SpellPctDamageModsDone(target, spell, SPELL_DIRECT_DAMAGE) *
        (100.0f + float(encoded - 1)) / (100.0f + float(CurrentPercent(caster)));
}
}

#endif
