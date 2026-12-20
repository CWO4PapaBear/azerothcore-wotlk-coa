class area52_air_ascendance_damage : public AllSpellScript
{
public:
    area52_air_ascendance_damage() :
        AllSpellScript("area52_air_ascendance_damage", {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !player->IsInWorld() || !target || !target->IsAlive() ||
            miss != SPELL_MISS_NONE || spell->IsTriggered() || spell->GetScriptValue(954831) ||
            !player->HasAura(954831, player->GetGUID()) ||
            !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 17364) ||
            target->IsImmunedToDamage(SPELL_SCHOOL_MASK_NATURE))
            return;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(2304844);
        if (!info || info->GetSchoolMask() != SPELL_SCHOOL_MASK_NATURE)
            return;
        int32 const bonus = int32(std::clamp(double(player->GetStat(STAT_SPIRIT)) * 0.25, 0.0, double(INT_MAX)));
        if (!bonus)
            return;
        spell->SetScriptValue(954831, 1);
        uint32 const damage = target->SpellDamageBonusTaken(player, info, uint32(bonus), SPELL_DIRECT_DAMAGE);
        SpellNonMeleeDamage strike(player, target, info, SPELL_SCHOOL_MASK_NATURE);
        player->CalculateSpellDamageTaken(&strike, int32(std::min<uint32>(damage, INT_MAX)), info);
        Unit::DealDamageMods(target, strike.damage, &strike.absorb);
        player->SendSpellNonMeleeDamageLog(&strike);
        player->DealSpellDamage(&strike, true);
    }
};
