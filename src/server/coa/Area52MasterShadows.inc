#include "Area52MasterShadowsRules.h"

namespace Area52MasterShadows
{
bool Active(Player* player, uint32 enchant)
{
    return AscensionFreePick::Applies(player) && player->HasAura(enchant) &&
        AscensionMysticEnchant::GrantsActive(player, enchant);
}

bool Matches(Player* player, SpellInfo const* info, uint32 original)
{
    return player && info && player->MatchesSpellInteraction(info->Id, original);
}

bool Gloom(Player* player, SpellInfo const* info)
{
    return Matches(player, info, Gloomblade);
}

bool Finisher(Player* player, SpellInfo const* info)
{
    return Matches(player, info, Eviscerate) || Matches(player, info, Rupture);
}

bool Source(Player* player, SpellInfo const* info, bool periodic)
{
    if (!info || info->Id == DarkIntent || info->Id == FlurryHit)
        return false;
    return Matches(player, info, Garrote) || Matches(player, info, Rupture) ||
        Matches(player, info, CrimsonTempest) ||
        (!periodic && (Matches(player, info, SinisterStrike) || Matches(player, info, Eviscerate) || Gloom(player, info)));
}

void Synchronize(Player* player)
{
    if (!AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player))
        return;
    if (!Active(player, Master))
        for (uint32 helper : {Apprentice, MasterBuff, MasterCrit})
            if (!AscensionMysticEnchant::HasIndependentGrant(player, helper, Master))
                player->RemoveAurasDueToSpell(helper, player->GetGUID());
    if (!Active(player, ShadowStrikes) &&
        !AscensionMysticEnchant::HasIndependentGrant(player, ShadowBuff, ShadowStrikes))
        player->RemoveAurasDueToSpell(ShadowBuff, player->GetGUID());
}
}

class aura_area52_master_shadows : public AuraScript
{
    PrepareAuraScript(aura_area52_master_shadows);
    bool Load() override
    {
        return GetUnitOwner() != nullptr;
    }
    bool Validate(SpellInfo const*) override
    {
        using namespace Area52MasterShadows;
        return ValidateSpellInfo({PestilenceSpread, DarkIntent, Apprentice, MasterBuff, MasterCrit, ShadowTrance});
    }
    bool Check(ProcEventInfo& event)
    {
        using namespace Area52MasterShadows;
        Player* owner = GetTarget()->ToPlayer();
        SpellInfo const* info = event.GetSpellInfo();
        bool const periodic = event.GetTypeMask() & PROC_FLAG_DONE_PERIODIC;
        if (!Active(owner, GetId()) || event.GetActor() != owner || !info ||
            !event.GetDamageInfo() || !event.GetDamageInfo()->GetDamage() || !event.GetActionTarget() ||
            !owner->IsValidAttackTarget(event.GetActionTarget()) ||
            (event.GetProcSpell() && event.GetProcSpell()->IsTriggered()))
            return false;
        if (GetId() == Pestilence)
            return !periodic && Matches(owner, info, SinisterStrike);
        if (GetId() == ShadowStrikes)
            return !periodic && info->DmgClass == SPELL_DAMAGE_CLASS_MELEE &&
                (owner->HasAura(NightfallFirst) || owner->HasAura(NightfallLast));
        return GetId() == Master && (Source(owner, info, periodic) ||
            (!periodic && Matches(owner, info, ShadowBolt) && event.GetProcSpell() &&
                event.GetProcSpell()->GetScriptValue(Master)));
    }
    void Proc(ProcEventInfo& event)
    {
        using namespace Area52MasterShadows;
        PreventDefaultAction();
        Player* owner = GetTarget()->ToPlayer();
        Unit* target = event.GetActionTarget();
        if (GetId() == Pestilence)
        {
            owner->CastSpell(target, PestilenceSpread, true);
            return;
        }
        if (GetId() == ShadowStrikes)
        {
            owner->CastCustomSpell(ShadowTrance, SPELLVALUE_BASE_POINT1,
                owner->HasAura(NightfallLast) ? -50 : -25, owner, true);
            return;
        }
        bool const nightfall = Matches(owner, event.GetSpellInfo(), ShadowBolt) &&
            event.GetProcSpell() && event.GetProcSpell()->GetScriptValue(Master);
        bool const critical = event.GetHitMask() & PROC_HIT_CRITICAL;
        CustomSpellValues values;
        values.AddSpellMod(SPELLVALUE_FORCED_CRIT_RESULT, nightfall || critical);
        for (unsigned index = 0; index < (nightfall ? 2u : 1u); ++index)
            owner->CastCustomSpell(DarkIntent, values, target, TRIGGERED_FULL_MASK);
        if (critical && !(event.GetTypeMask() & PROC_FLAG_DONE_PERIODIC) &&
            (Matches(owner, event.GetSpellInfo(), SinisterStrike) || Gloom(owner, event.GetSpellInfo())))
            owner->CastSpell(owner, Apprentice, true);
    }
    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_master_shadows::Check);
        OnProc += AuraProcFn(aura_area52_master_shadows::Proc);
    }
};

class area52_master_shadows_casts : public AllSpellScript
{
public:
    area52_master_shadows_casts() : AllSpellScript("area52_master_shadows_casts",
        {ALLSPELLHOOK_ON_PREPARE, ALLSPELLHOOK_ON_BEFORE_EFFECTS}) { }
    void OnSpellPrepare(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52MasterShadows;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || !AscensionFreePick::Applies(player))
            return;
        if (info->Id == FlurryHit)
        {
            float percent = 100.0f;
            for (uint32 talent : {18427u, 18428u, 18429u, 61330u, 61331u})
                if (AuraEffect const* effect = player->GetAuraEffect(talent, EFFECT_0))
                    percent = std::max(percent, 100.0f + effect->GetAmount());
            if (Item* weapon = player->GetWeaponForAttack(BASE_ATTACK, true))
                if (weapon->GetTemplate()->InventoryType == INVTYPE_2HWEAPON)
                    percent *= 0.8f;
            spell->SetScriptWeaponDamageMultiplier(percent / 100.0f);
            return;
        }
        if (spell->IsTriggered())
            return;
        Aura* tranceAura = player->GetAura(ShadowTrance, player->GetGUID());
        bool const trance = tranceAura && spell->m_appliedMods.count(tranceAura);
        if (Matches(player, info, ShadowBolt))
            spell->SetScriptValue(Master, trance && Active(player, Master));
        if (Matches(player, info, ShadowBolt) || Matches(player, info, Seed))
            spell->SetScriptValue(ShadowStrikes, trance && Active(player, ShadowStrikes));
    }
    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52MasterShadows;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || spell->IsTriggered() || !AscensionFreePick::Applies(player))
            return;
        if (spell->GetScriptValue(ShadowStrikes) && Active(player, ShadowStrikes))
        {
            spell->SetScriptValue(ShadowStrikes, 0);
            player->CastSpell(player, ShadowBuff, true);
        }
        if (Active(player, Master) && Finisher(player, info))
            if (Aura* stacks = player->GetAura(Apprentice, player->GetGUID());
                stacks && stacks->GetStackAmount() == stacks->GetSpellInfo()->StackAmount)
            {
                player->RemoveAurasDueToSpell(Apprentice, player->GetGUID());
                player->CastSpell(player, MasterBuff, true);

            }
    }
};

class area52_master_shadows_metadata : public GlobalScript
{
public:
    area52_master_shadows_metadata() : GlobalScript("area52_master_shadows_metadata") { }
    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        using namespace Area52MasterShadows;
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == FlurryHit)
        {
            info->Effects[EFFECT_0].Effect = SPELL_EFFECT_WEAPON_DAMAGE;
            info->Effects[EFFECT_2].Effect = SPELL_EFFECT_WEAPON_PERCENT_DAMAGE;
            info->Effects[EFFECT_2].BasePoints = 99;
            info->Effects[EFFECT_2].DieSides = 1;
            info->Effects[EFFECT_2].TargetA = info->Effects[EFFECT_0].TargetA;
            info->Effects[EFFECT_2].TargetB = info->Effects[EFFECT_0].TargetB;
            info->AscensionFlatAfterWeaponPercent = true;
        }
        if (info->Id == Stab)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_OVERRIDE_CLASS_SCRIPTS;
            info->Effects[EFFECT_0].MiscValue = ASCENSION_DIRECT_AP_COEFFICIENT_FLAT;
        }
        if (info->Id == PestilenceSpread)
            for (auto& effect : info->Effects)
                if (effect.Effect == SPELL_EFFECT_ASCENSION_SPREAD_AURA)
                    effect.RadiusEntry = sSpellRadiusStore.LookupEntry(13);
        if (info->Id == FindWeakness)
        {
            info->Effects[EFFECT_1].BasePoints = info->Effects[EFFECT_0].BasePoints;
            for (SpellEffIndex index : {EFFECT_0, EFFECT_1})
                info->Effects[index].SpellClassMask = flag96(0xFFFFFFFFu, 0xFFFFFFFFu, 0xFFFFFFFFu);
        }
        if (info->Id == Master || info->Id == Apprentice)
        {
            info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_1].TriggerSpell = 0;
        }
        if (info->Id == Apprentice)
            info->ProcFlags = 0;
        if (info->Id == MasterBuff)
        {
            info->Effects[EFFECT_1].Effect = SPELL_EFFECT_APPLY_AURA;
            info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL;
            info->Effects[EFFECT_1].BasePoints = 9;
            info->Effects[EFFECT_1].DieSides = 1;
        }
    }
};

bool HasArea52MasterShadowsHandlers(uint32 spell)
{
    using namespace Area52MasterShadows;
    std::vector<uint32> helpers;
    switch (spell)
    {
        case Pestilence:
            helpers = {PestilenceSpread, 172, 997103};
            break;
        case ShadowStrikes:
            helpers = {ShadowTrance, ShadowBuff, NightfallFirst, NightfallLast};
            break;
        case Master:
            helpers = {Apprentice, MasterBuff, DarkIntent, MasterCrit};
            if (!sSpellMgr->GetSpellBonusData(DarkIntent))
                return false;
            break;
        default:
            return false;
    }
    if (!sSpellMgr->GetSpellProcEntry(spell))
        return false;
    for (uint32 helper : helpers)
        if (!sSpellMgr->GetSpellInfo(helper))
            return false;
    std::list<AuraScript*> scripts;
    sScriptMgr->CreateAuraScripts(spell, scripts);
    bool found = false;
    for (auto* script : scripts)
    {
        found |= *script->_GetScriptName() == "aura_area52_master_shadows";
        delete script;
    }
    return found;
}
