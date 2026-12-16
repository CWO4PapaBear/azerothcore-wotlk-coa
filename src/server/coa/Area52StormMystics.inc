namespace Area52StormMystics
{
constexpr uint32 Discharge = 954035;
constexpr uint32 Supercharged = 954036;
constexpr uint32 Stun = 954037;
constexpr uint32 DischargeCooldown = 954618;
constexpr uint32 ThunderLightning = 954218;
constexpr uint32 Stormgarde = 982875;
constexpr uint32 StormgardeDamage = 982876;
constexpr uint32 StormgardeTargetBase = 0xA5209000;
constexpr uint32 ConsumedShield = 251529;

bool Active(Player* player, uint32 enchant)
{
    return player && AscensionFreePick::Applies(player) && player->HasAura(enchant) &&
        AscensionMysticEnchant::GrantsActive(player, enchant);
}

AuraEffect const* Shield(Player* player)
{
    return player ? player->GetAuraEffect(SPELL_AURA_PROC_TRIGGER_SPELL, SPELLFAMILY_SHAMAN,
        0x400, 0, 0, player->GetGUID()) : nullptr;
}

bool Matches(Player* player, SpellInfo const* info, uint32 original)
{
    return player && info && player->MatchesSpellInteraction(info->Id, original);
}

bool Orb(SpellInfo const* info)
{
    return info && sSpellMgr->GetFirstSpellInChain(sSpellMgr->GetSpellTwinSource(info->Id)) == 26364;
}

bool CastWindow(Player* player)
{
    if (!Active(player, Discharge) || !Shield(player))
        return false;
    Spell* cast = player->GetCurrentSpell(CURRENT_GENERIC_SPELL);
    return cast && !cast->IsTriggered() && !cast->GetScriptValue(Discharge) && cast->GetCastTime() > 0 &&
        (Matches(player, cast->GetSpellInfo(), 403) || Matches(player, cast->GetSpellInfo(), 421));
}

void Synchronize(Player* player)
{
    if (!player || !AscensionFreePick::Applies(player) || !player->IsInWorld())
        return;
    if (AuraEffect const* shield = Shield(player))
        if (uint8 const maximum = shield->GetBase()->CalcMaxCharges(player);
            shield->GetBase()->GetCharges() > maximum)
            shield->GetBase()->SetCharges(maximum);
    if (!AscensionMysticEnchant::CollectionLoaded(player))
        return;
    if (!CastWindow(player) || player->HasAura(DischargeCooldown))
        player->RemoveAurasDueToSpell(Supercharged, player->GetGUID());
}

void Scale(TargetInfo& hit, float factor)
{
    hit.damage = int32(float(hit.damage) * factor);
    hit.damageBeforeTakenMods = int32(float(hit.damageBeforeTakenMods) * factor);
    hit.area52AgilityCriticalDamage *= factor;
}

void ReduceThunderClapCooldown(Player* player)
{
    for (auto const& [rank, state] : player->GetSpellMap())
        if (player->MatchesSpellInteraction(rank, 6343))
            player->ModifySpellCooldown(rank, -2000);
}

void StormgardeBurst(Player* player, Unit* target, AuraEffect const* shield)
{
    SpellInfo const* source = sSpellMgr->GetSpellInfo(sSpellMgr->GetSpellTwinSource(shield->GetId()));
    if (!source)
        return;
    uint32 const id = sSpellMgr->GetSpellTwinFor(
        sSpellMgr->GetSpellWithRank(26364, source->GetRank()), shield->GetId());
    SpellInfo const* orb = sSpellMgr->GetSpellInfo(id);
    if (!orb)
        return;
    shield->GetBase()->SetCharges(shield->GetBase()->CalcMaxCharges(player));
    std::list<Unit*> candidates;
    Acore::AnyUnfriendlyUnitInObjectRangeCheck check(target, player, 10.0f);
    Acore::UnitListSearcher<Acore::AnyUnfriendlyUnitInObjectRangeCheck> searcher(target, candidates, check);
    Cell::VisitObjects(target, searcher, 10.0f);
    candidates.sort([target](Unit* left, Unit* right)
        { return target->GetDistance(left) < target->GetDistance(right); });
    std::vector<Unit*> selected;
    if (target->IsAlive())
        selected.push_back(target);
    uint32 remaining = 4;
    for (Unit* candidate : candidates)
        if (candidate != target && candidate->IsAlive() && player->IsValidAttackTarget(candidate) &&
            target->IsWithinLOSInMap(candidate) && player->IsWithinLOSInMap(candidate))
        {
            selected.push_back(candidate);
            if (!--remaining)
                break;
        }
    if (selected.empty())
        return;
    Spell* burst = new Spell(player, orb, TRIGGERED_FULL_MASK);
    burst->SetScriptValue(StormgardeDamage, 1);
    for (uint32 index = 1; index < selected.size(); ++index)
        burst->SetScriptValue(StormgardeTargetBase + index, selected[index]->GetGUID().GetRawValue());
    SpellCastTargets targets;
    targets.SetUnitTarget(selected.front());
    burst->prepare(&targets);
}

void AddStormgardeTargets(Spell* spell, Player* player)
{
    for (uint32 index = 1; index < 5; ++index)
        if (uint64 const raw = spell->GetScriptValue(StormgardeTargetBase + index))
            if (Unit* target = ObjectAccessor::GetUnit(*player, ObjectGuid(raw)); target && target->IsAlive() &&
                player->IsValidAttackTarget(target) && player->IsWithinLOSInMap(target))
                spell->AddUnitTargetForScript(target, 1);
}
}

class area52_storm_mystic_casts : public AllSpellScript
{
public:
    area52_storm_mystic_casts() : AllSpellScript("area52_storm_mystic_casts",
        {ALLSPELLHOOK_ON_PREPARE, ALLSPELLHOOK_ON_CAST_CANCEL, ALLSPELLHOOK_ON_BEFORE_EFFECTS,
            ALLSPELLHOOK_ON_CALCULATED_TARGET, ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellPrepare(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52StormMystics;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (spell && !spell->IsTriggered() && CastWindow(player) &&
            player->GetCurrentSpell(CURRENT_GENERIC_SPELL) == spell && !player->HasAura(DischargeCooldown) &&
            (Matches(player, info, 403) || Matches(player, info, 421)))
            player->CastSpell(player, Supercharged, true);
    }

    void OnSpellCastCancel(Spell* spell, Unit* caster, SpellInfo const* info, bool) override
    {
        using namespace Area52StormMystics;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (spell && !spell->IsTriggered() && player && AscensionFreePick::Applies(player) &&
            (Matches(player, info, 403) || Matches(player, info, 421)))
        {
            spell->SetScriptValue(Discharge, 1);
            player->RemoveAurasDueToSpell(Supercharged, player->GetGUID());
        }
    }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52StormMystics;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || !player || !AscensionFreePick::Applies(player))
            return;
        if (spell->GetScriptValue(StormgardeDamage) && Orb(info))
            AddStormgardeTargets(spell, player);
        if (!spell->IsTriggered() && Active(player, Stormgarde) &&
            (Matches(player, info, 1464) || Matches(player, info, 23922) || Matches(player, info, 53600)))
            if (AuraEffect const* shield = Shield(player))
                spell->SetScriptValue(StormgardeDamage, shield->GetId());
        if (!spell->IsTriggered() && (Matches(player, info, 403) || Matches(player, info, 421)))
        {
            spell->SetScriptValue(Discharge, 1);
            player->RemoveAurasDueToSpell(Supercharged, player->GetGUID());
        }
        if (Active(player, ThunderLightning) &&
            (Matches(player, info, 6343) || Matches(player, info, 46968)))
            if (AuraEffect const* shield = Shield(player))
                spell->SetScriptValue(ThunderLightning, shield->GetBase()->GetCharges());
        if (!spell->IsTriggered() && player->HasAura(51527) && Matches(player, info, 17364) &&
            !spell->GetScriptValue(51527))
            if (AuraEffect const* shield = Shield(player))
            {
                spell->SetScriptValue(51527, 1);
                Aura* aura = shield->GetBase();
                aura->SetCharges(std::min<uint32>(aura->GetCharges() + 3, aura->CalcMaxCharges(player)));
            }
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit*, TargetInfo& hit) override
    {
        using namespace Area52StormMystics;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) || hit.damage <= 0)
            return;
        if (Active(player, ThunderLightning))
            if (uint32 const charges = spell->GetScriptValue(ThunderLightning))
                Scale(hit, 1.0f + 0.03f * charges);
        if (Orb(spell->GetSpellInfo()) && CastWindow(player))
            Scale(hit, 2.0f);
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        using namespace Area52StormMystics;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!target || !player || !AscensionFreePick::Applies(player) || miss != SPELL_MISS_NONE)
            return;
        if (damage && Active(player, ThunderLightning) && Orb(spell->GetSpellInfo()) &&
            !spell->GetScriptValue(ThunderLightning))
        {
            spell->SetScriptValue(ThunderLightning, 1);
            ReduceThunderClapCooldown(player);
        }
        if (!spell->IsTriggered() && Active(player, Stormgarde) && !spell->GetScriptValue(Stormgarde) &&
            (Matches(player, spell->GetSpellInfo(), 1464) || Matches(player, spell->GetSpellInfo(), 23922) ||
                Matches(player, spell->GetSpellInfo(), 53600)))
        {
            uint32 const consumed = spell->GetScriptValue(ConsumedShield);
            if (!Shield(player) && consumed && consumed == spell->GetScriptValue(StormgardeDamage))
                player->CastSpell(player, consumed, true);
            if (AuraEffect const* shield = Shield(player))
            {
                spell->SetScriptValue(Stormgarde, 1);
                StormgardeBurst(player, target, shield);
            }
        }
    }
};

class spell_area52_supercharged : public AuraScript
{
    PrepareAuraScript(spell_area52_supercharged);

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({954035, 954037, 954618});
    }

    bool Check(ProcEventInfo& event)
    {
        using namespace Area52StormMystics;
        Player* player = GetTarget()->ToPlayer();
        DamageInfo* damage = event.GetDamageInfo();
        return player && event.GetActionTarget() == player && damage && damage->GetDamage() &&
            CastWindow(player) && !player->HasAura(DischargeCooldown);
    }

    void Proc(AuraEffect const*, ProcEventInfo&)
    {
        using namespace Area52StormMystics;
        PreventDefaultAction();
        Unit* player = GetTarget();
        player->CastSpell(player, DischargeCooldown, true);
        player->CastSpell(player, Stun, true);
        Remove();
    }

    void Tick(AuraEffect const*)
    {
        using namespace Area52StormMystics;
        if (!CastWindow(GetTarget()->ToPlayer()) || GetTarget()->HasAura(DischargeCooldown))
            Remove();
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(spell_area52_supercharged::Check);
        OnEffectProc += AuraEffectProcFn(spell_area52_supercharged::Proc, EFFECT_1, SPELL_AURA_PROC_TRIGGER_SPELL);
        OnEffectPeriodic += AuraEffectPeriodicFn(spell_area52_supercharged::Tick, EFFECT_2, SPELL_AURA_PERIODIC_DUMMY);
    }
};

class area52_storm_mystic_metadata : public GlobalScript
{
public:
    area52_storm_mystic_metadata() : GlobalScript("area52_storm_mystic_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        using namespace Area52StormMystics;
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == Discharge || info->Id == ThunderLightning || info->Id == Stormgarde)
        {
            info->ProcFlags = 0;
            for (auto& effect : info->Effects)
                if (effect.IsAura())
                {
                    effect.ApplyAuraName = SPELL_AURA_DUMMY;
                    effect.TriggerSpell = 0;
                }
        }
        if (info->Id == Supercharged)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
            info->DurationEntry = sSpellDurationStore.LookupEntry(21);
            info->Effects[EFFECT_2].Amplitude = 100;
        }
        if (info->Id == Stun)
        {
            info->Effects[EFFECT_1].Effect = 0;
            info->Effects[EFFECT_2].Effect = 0;
        }
        if (info->Id == DischargeCooldown)
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
    }
};

bool HasArea52StormMysticHandlers(uint32 enchant)
{
    using namespace Area52StormMystics;
    SpellInfo const* info = sSpellMgr->GetSpellInfo(enchant);
    if (!info || info->Effects[EFFECT_0].ApplyAuraName != SPELL_AURA_DUMMY)
        return false;
    if (enchant == ThunderLightning)
        return sSpellMgr->GetSpellInfo(324) && sSpellMgr->GetSpellInfo(6343) && sSpellMgr->GetSpellInfo(46968);
    if (enchant == Stormgarde)
        return sSpellMgr->GetSpellInfo(324) && sSpellMgr->GetSpellInfo(26364) &&
            sSpellMgr->GetSpellInfo(1464) && sSpellMgr->GetSpellInfo(23922) && sSpellMgr->GetSpellInfo(53600);
    if (enchant != Discharge || !sSpellMgr->GetSpellProcEntry(Supercharged))
        return false;
    std::list<AuraScript*> scripts;
    sScriptMgr->CreateAuraScripts(Supercharged, scripts);
    bool bound = false;
    for (auto* script : scripts)
    {
        bound |= *script->_GetScriptName() == "spell_area52_supercharged";
        delete script;
    }
    return bound && sSpellMgr->GetSpellInfo(Stun) && sSpellMgr->GetSpellInfo(DischargeCooldown);
}
