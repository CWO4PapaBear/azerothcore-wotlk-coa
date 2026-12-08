/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */

#include "AscensionHeroRogue.h"
#include "AscensionFreePick.h"
#include "Area52MysticRealm.h"
#include "Random.h"
#include "Containers.h"
#include "Player.h"
#include "ScriptMgr.h"
#include "SpellAuraEffects.h"
#include "SpellAuras.h"
#include "Spell.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "SpellScript.h"
#include "Unit.h"
#include <algorithm>
#include <array>

namespace
{
enum HeroRogueSpells : uint32
{
    GrapplingHookFollowUp = 760094,
    MassacreEnchant       = 415001
};

constexpr std::array<uint32, 8> ROLL_THE_BONES_ENHANCEMENTS = { 760082, 760083, 760084, 760085, 760086, 760087, 760088,
    760089 };

constexpr uint32 SHIV_FLAG0 = 0x20000000;

constexpr std::array<uint32, 12> EVISCERATE_RANKS = { 2098, 6760, 6761, 6762, 8623, 8624, 11299, 11300, 31016, 26865,
    48667, 48668 };
constexpr std::array<uint32, 6> ENVENOM_RANKS = { 32645, 32660, 32661, 32684, 57992, 57993 };
constexpr std::array<uint32, 9> RUPTURE_RANKS = { 1943, 8639, 8640, 11273, 11274, 11275, 26867, 48671, 48672 };
constexpr std::array<uint32, 8> CRIMSON_TEMPEST_RANKS = { 954809, 954883, 954884, 954885, 954886, 954887, 954888,
    954889 };
constexpr std::array<uint32, 7> SHURIKEN_TOSS_RANKS = { 954835, 955223, 955224, 955225, 955226, 955227, 955228 };

template <std::size_t Count>
bool IsAnyOf(std::array<uint32, Count> const& ranks, uint32 spellId)
{
    return std::find(ranks.begin(), ranks.end(), spellId) != ranks.end();
}

void SetPowerBonus(SpellInfo* spellInfo, bool periodic, float square, float flat)
{
    for (uint8 i = 0; i < MAX_SPELL_EFFECTS; ++i)
    {
        SpellEffectInfo const& effect = spellInfo->Effects[i];
        if (periodic ? effect.IsAura(SPELL_AURA_PERIODIC_DAMAGE) : effect.IsEffect(SPELL_EFFECT_SCHOOL_DAMAGE))
        {
            spellInfo->ComboPointPowerSquare[i] = square;
            spellInfo->ComboPointPowerFlat[i] = flat;
            return;
        }
    }
}

uint32 ComboPoints(Unit* caster)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    return player ? std::min<uint32>(player->GetComboPoints(), 5) : 0;
}
}

class aura_hero_rogue_crimson_tempest_bleed : public AuraScript
{
    PrepareAuraScript(aura_hero_rogue_crimson_tempest_bleed);

    void CalculateAmount(AuraEffect const* aurEff, int32& amount, bool& canBeRecalculated)
    {
        if (Unit* caster = GetCaster())
        {
            canBeRecalculated = false;
            amount += GetSpellInfo()->GetComboPointPowerBonus(caster, aurEff->GetEffIndex(), ComboPoints(caster));
        }
    }

    void Register() override
    {
        DoEffectCalcAmount += AuraEffectCalcAmountFn(aura_hero_rogue_crimson_tempest_bleed::CalculateAmount, EFFECT_ALL,
            SPELL_AURA_PERIODIC_DAMAGE);
    }
};

class aura_hero_rogue_blade_twisting : public AuraScript
{
    PrepareAuraScript(aura_hero_rogue_blade_twisting);

    bool CheckProc(ProcEventInfo& eventInfo)
    {
        if (sSpellMgr->GetSpellTwinSource(GetId()) != GetId())
            return eventInfo.GetDamageInfo() && eventInfo.GetDamageInfo()->GetDamage();

        SpellInfo const* spellInfo = eventInfo.GetSpellInfo();
        if (!spellInfo)
            return false;
        return spellInfo->Id == GrapplingHookFollowUp ||
            (spellInfo->SpellFamilyName == SPELLFAMILY_ROGUE && (spellInfo->SpellFamilyFlags[0] & SHIV_FLAG0));
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_hero_rogue_blade_twisting::CheckProc);
    }
};

class spell_hero_rogue_killing_spree_massacre : public SpellScript
{
    PrepareSpellScript(spell_hero_rogue_killing_spree_massacre);

    void HandleMassacre(SpellEffIndex effIndex)
    {
        if (!GetCaster()->HasAura(MassacreEnchant))
            PreventHitDefaultEffect(effIndex);
    }

    void Register() override
    {
        OnEffectLaunch += SpellEffectFn(spell_hero_rogue_killing_spree_massacre::HandleMassacre, EFFECT_1,
            SPELL_EFFECT_TRIGGER_SPELL);
        OnEffectLaunch += SpellEffectFn(spell_hero_rogue_killing_spree_massacre::HandleMassacre, EFFECT_2,
            SPELL_EFFECT_TRIGGER_SPELL);
        OnEffectLaunchTarget += SpellEffectFn(spell_hero_rogue_killing_spree_massacre::HandleMassacre, EFFECT_1,
            SPELL_EFFECT_TRIGGER_SPELL);
        OnEffectLaunchTarget += SpellEffectFn(spell_hero_rogue_killing_spree_massacre::HandleMassacre, EFFECT_2,
            SPELL_EFFECT_TRIGGER_SPELL);
    }
};

class spell_ascension_roll_the_bones : public SpellScript
{
    PrepareSpellScript(spell_ascension_roll_the_bones);

    bool Load() override { return !AscensionFreePick::Enabled(); }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo(ROLL_THE_BONES_ENHANCEMENTS); }

    void RollEnhancement(SpellEffIndex effIndex)
    {
        PreventHitDefaultEffect(effIndex);
        Unit* caster = GetCaster();
        for (uint32 enhancement : ROLL_THE_BONES_ENHANCEMENTS)
            caster->RemoveAurasDueToSpell(enhancement, caster->GetGUID());
        caster->CastSpell(caster, Acore::Containers::SelectRandomContainerElement(ROLL_THE_BONES_ENHANCEMENTS),
            TRIGGERED_FULL_MASK);
    }

    void Register() override
    {
        OnEffectHit += SpellEffectFn(spell_ascension_roll_the_bones::RollEnhancement, EFFECT_1,
            SPELL_EFFECT_ASCENSION_TRIGGER_RANDOM_SPELL);
    }
};

class spell_area52_smoke_bomb_defense : public SpellScript
{
    PrepareSpellScript(spell_area52_smoke_bomb_defense);

    bool Load() override { return AscensionFreePick::Applies(GetCaster()->ToPlayer()); }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({ 954533 }); }

    void Defend()
    {
        GetCaster()->CastSpell(GetCaster(), 954533, TRIGGERED_FULL_MASK);
    }

    void Register() override
    {
        AfterCast += SpellCastFn(spell_area52_smoke_bomb_defense::Defend);
    }
};

class spell_area52_dispatch : public SpellScript
{
    PrepareSpellScript(spell_area52_dispatch);

    bool Load() override { return AscensionFreePick::Applies(GetCaster()->ToPlayer()); }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({ 954554 }); }

    void Damage(SpellEffIndex)
    {
        float const power = ComboPoints(GetCaster()) * GetCaster()->GetTotalAttackPowerValue(BASE_ATTACK);
        SetEffectValue(GetEffectValue() + irand(int32(power * 0.056f), int32(power * 0.07f)));
    }

    void Empower(SpellEffIndex)
    {
        Unit* target = GetHitUnit();
        if (target && target->HealthBelowPct(35))
            GetCaster()->CastSpell(GetCaster(), 954554, TRIGGERED_FULL_MASK);
    }

    void Register() override
    {
        OnEffectLaunchTarget += SpellEffectFn(spell_area52_dispatch::Damage, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        OnEffectHitTarget += SpellEffectFn(spell_area52_dispatch::Empower, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
    }
};

constexpr std::array<uint32, 6> AREA52_GLOOMBLADE_RANKS = { 760050, 760412, 760413, 760414, 760415, 760416 };
constexpr std::array<uint32, 6> AREA52_GLOOMBLADE_PAYLOADS = { 760193, 760425, 760426, 760427, 760428, 760429 };

class spell_area52_gloomblade : public SpellScript
{
    PrepareSpellScript(spell_area52_gloomblade);

    bool Load() override { return AscensionFreePick::Applies(GetCaster()->ToPlayer()); }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo(AREA52_GLOOMBLADE_PAYLOADS); }

    void Mark(SpellEffIndex index)
    {
        auto rank = std::find(AREA52_GLOOMBLADE_RANKS.begin(), AREA52_GLOOMBLADE_RANKS.end(), GetSpellInfo()->Id);
        if (rank == AREA52_GLOOMBLADE_RANKS.end() || !GetHitUnit())
            return;
        PreventHitDefaultEffect(index);
        int32 payload = AREA52_GLOOMBLADE_PAYLOADS[rank - AREA52_GLOOMBLADE_RANKS.begin()];
        GetCaster()->CastCustomSpell(GetHitUnit(), 760187, &payload, nullptr, nullptr, true);
    }

    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_area52_gloomblade::Mark, EFFECT_2, SPELL_EFFECT_TRIGGER_SPELL);
    }
};

class aura_area52_gloomblade : public AuraScript
{
    PrepareAuraScript(aura_area52_gloomblade);

    bool Load() override
    {
        return GetCaster() && AscensionFreePick::Applies(GetCaster()->ToPlayer());
    }

    bool Check(ProcEventInfo& event)
    {
        Unit* caster = GetCaster();
        auto const* damage = event.GetDamageInfo();
        auto const* spell = event.GetSpellInfo();
        return caster && event.GetActor() == caster && event.GetActionTarget() == GetTarget() &&
            AscensionFreePick::Applies(caster->ToPlayer()) && caster->HasSpell(760050) &&
            damage && damage->GetDamage() && spell && spell->DmgClass == SPELL_DAMAGE_CLASS_MELEE &&
            event.GetProcSpell() && !event.GetProcSpell()->IsTriggered();
    }

    void Proc(AuraEffect const* effect, ProcEventInfo&)
    {
        PreventDefaultAction();
        uint32 payload = uint32(effect->GetAmount());
        if (std::find(AREA52_GLOOMBLADE_PAYLOADS.begin(), AREA52_GLOOMBLADE_PAYLOADS.end(), payload) !=
            AREA52_GLOOMBLADE_PAYLOADS.end())
            if (Unit* caster = GetCaster())
                caster->CastSpell(GetTarget(), payload, true, nullptr, effect);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_gloomblade::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_gloomblade::Proc, EFFECT_0, SPELL_AURA_DUMMY);
    }
};

class area52_rogue_ability_metadata : public GlobalScript
{
public:
    area52_rogue_ability_metadata() : GlobalScript("area52_rogue_ability_metadata",
        { GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR }) { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        constexpr std::array<uint32, 7> dispatchRanks = { 954553, 954555, 954556, 954557, 954558, 954559, 954560 };
        if (std::find(dispatchRanks.begin(), dispatchRanks.end(), info->Id) != dispatchRanks.end())
            info->Effects[EFFECT_0].BonusMultiplier = 0.0f;
        if (info->Id == 5277 || info->Id == 26669)
        {
            SpellEffectInfo& ranged = info->Effects[EFFECT_1];
            ranged.Effect = SPELL_EFFECT_APPLY_AURA;
            ranged.TargetA = SpellImplicitTargetInfo(TARGET_UNIT_CASTER);
            ranged.TargetB = SpellImplicitTargetInfo(0);
            ranged.ApplyAuraName = SPELL_AURA_MOD_ATTACKER_RANGED_HIT_CHANCE;
            ranged.BasePoints = -info->Effects[EFFECT_0].CalcValue() - 1;
            ranged.DieSides = 1;
        }
        if (info->Id == 954554)
            info->ProcCharges = 1;
        if (info->Id == 954501)
            for (uint8 index : { EFFECT_0, EFFECT_2 })
                if (info->Effects[index].ApplyAuraName == 336)
                    info->Effects[index].ApplyAuraName = SPELL_AURA_DUMMY;
        if (info->Id == 760187)
        {
            info->ProcFlags = PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS;
            info->ProcChance = 100;
        }
    }
};

class area52_evasion_cast final : public AllSpellScript
{
public:
    area52_evasion_cast() : AllSpellScript("area52_evasion_cast",
        { ALLSPELLHOOK_ON_SPELL_CHECK_CAST, ALLSPELLHOOK_ON_HIT_RESULT }) { }

    void OnSpellCheckCast(Spell* spell, bool, SpellCastResult& result) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (result == SPELL_CAST_OK && AscensionFreePick::Applies(player) &&
            player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 5277) && player->HasAura(954672))
            result = SPELL_FAILED_NOT_READY;
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (miss == SPELL_MISS_NONE && AscensionFreePick::Applies(player) && target == player &&
            player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 5277) && !player->HasSpell(973827) &&
            !player->HasAura(954672))
            player->CastSpell(player, 954672, true);
    }
};

class area52_evasion_stun final : public UnitScript
{
public:
    area52_evasion_stun() : UnitScript("area52_evasion_stun", true, { UNITHOOK_ON_AURA_APPLY }) { }

    void OnAuraApply(Unit* unit, Aura* aura) override
    {
        Player* player = unit ? unit->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !aura || !aura->GetSpellInfo()->HasAura(SPELL_AURA_MOD_STUN))
            return;
        for (uint32 spell : {5277u, 26669u})
            player->RemoveAurasDueToSpell(spell);
    }
};

void ApplyAscensionHeroRogueContracts(SpellInfo* spellInfo)
{
    uint32 const id = spellInfo->Id;
    if (IsAnyOf(EVISCERATE_RANKS, id) || IsAnyOf(ENVENOM_RANKS, id))
        SetPowerBonus(spellInfo, false, 0.02f, 0.0f);
    else if (IsAnyOf(RUPTURE_RANKS, id))
        SetPowerBonus(spellInfo, true, 0.0039f, 0.0f);
    else if (IsAnyOf(CRIMSON_TEMPEST_RANKS, id))
    {
        SetPowerBonus(spellInfo, false, 0.015f, 0.02f);
        SetPowerBonus(spellInfo, true, 0.002f, 0.01f);
    }
    else if (IsAnyOf(SHURIKEN_TOSS_RANKS, id))
        spellInfo->UseRangedAttackPowerForDamage = true;
}

void AddSC_AscensionHeroRogue()
{
    RegisterSpellScript(spell_area52_smoke_bomb_defense);
    RegisterSpellScript(spell_area52_dispatch);
    RegisterSpellScript(spell_area52_gloomblade);
    RegisterSpellScript(aura_area52_gloomblade);
    new area52_rogue_ability_metadata();
    new area52_evasion_cast();
    new area52_evasion_stun();
    RegisterSpellScript(aura_hero_rogue_crimson_tempest_bleed);
    RegisterSpellScript(aura_hero_rogue_blade_twisting);
    RegisterSpellScript(spell_hero_rogue_killing_spree_massacre);
    RegisterSpellScript(spell_ascension_roll_the_bones);
}
