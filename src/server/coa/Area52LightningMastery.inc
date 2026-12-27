namespace Area52LightningMastery
{
bool IsDamagingCritical(Unit* owner, ProcEventInfo& event)
{
    Player* player = owner ? owner->ToPlayer() : nullptr;
    DamageInfo const* damage = event.GetDamageInfo();
    return AscensionFreePick::Applies(player) && event.GetActor() == player &&
        event.GetSpellInfo() && event.GetActionTarget() && (event.GetHitMask() & PROC_HIT_CRITICAL) &&
        damage && (damage->GetDamage() || damage->GetAbsorb()) &&
        (damage->GetDamageType() == SPELL_DIRECT_DAMAGE || damage->GetDamageType() == DOT);
}
}

class aura_area52_lightning_mastery_generation : public AuraScript
{
    PrepareAuraScript(aura_area52_lightning_mastery_generation);

    bool Load() override
    {
        return AscensionFreePick::Applies(GetTarget()->ToPlayer());
    }

    bool Validate(SpellInfo const* info) override
    {
        return info && info->Effects[EFFECT_0].IsAura(SPELL_AURA_PROC_TRIGGER_SPELL) &&
            info->Effects[EFFECT_0].TriggerSpell == 453313 && ValidateSpellInfo({453313});
    }

    bool Check(ProcEventInfo& event)
    {
        return GetCasterGUID() == GetTarget()->GetGUID() &&
            Area52LightningMastery::IsDamagingCritical(GetTarget(), event);
    }

    void Proc(AuraEffect const* effect, ProcEventInfo&)
    {
        PreventDefaultAction();
        GetTarget()->CastSpell(GetTarget(), 453313, true, nullptr, effect);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_lightning_mastery_generation::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_lightning_mastery_generation::Proc,
            EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class aura_area52_raw_power : public AuraScript
{
    PrepareAuraScript(aura_area52_raw_power);

    bool Load() override
    {
        return AscensionFreePick::Applies(GetTarget()->ToPlayer());
    }

    bool Validate(SpellInfo const* info) override
    {
        return info && info->Effects[EFFECT_1].IsAura(SPELL_AURA_PROC_TRIGGER_SPELL) &&
            info->Effects[EFFECT_1].TriggerSpell == 453314 && ValidateSpellInfo({453314});
    }

    bool Check(ProcEventInfo& event)
    {
        Player* player = GetTarget()->ToPlayer();
        return player && GetCasterGUID() == player->GetGUID() &&
            Area52LightningMastery::IsDamagingCritical(player, event) &&
            (player->MatchesSpellInteraction(event.GetSpellInfo()->Id, 403) ||
                player->MatchesSpellInteraction(event.GetSpellInfo()->Id, 421));
    }

    void Proc(AuraEffect const* effect, ProcEventInfo&)
    {
        PreventDefaultAction();
        Unit* owner = GetTarget();
        owner->CastSpell(owner, 453314, true, nullptr, effect);
        owner->RemoveAurasDueToSpell(GetId(), owner->GetGUID());
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_raw_power::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_raw_power::Proc, EFFECT_1, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};
