class Area52CarnageAbilityMetadata final : public GlobalScript
{
public:
    Area52CarnageAbilityMetadata() : GlobalScript("Area52CarnageAbilityMetadata", {GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR}) { }
    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!info || !Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == 760101 || info->Id == 760120)
            info->AttributesCu |= SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED;
        if (info->Id == 760120 && !info->Effects[EFFECT_1].Effect)
        {
            SpellEffectInfo& healing = info->Effects[EFFECT_1];
            healing.Effect = SPELL_EFFECT_APPLY_AURA;
            healing.ApplyAuraName = SPELL_AURA_MOD_HEALING_PCT;
            healing.BasePoints = -1;
            healing.DieSides = 1;
            healing.MiscValue = 127;
            healing.TargetA = SpellImplicitTargetInfo(TARGET_UNIT_CASTER);
            healing.TargetB = SpellImplicitTargetInfo(0);
        }
        constexpr std::array<uint32, 20> rendRanks = {
            772, 6546, 6547, 6548, 11572, 11573, 11574, 25208, 46845, 47465,
            986011, 986012, 986013, 986014, 986015, 986016, 986017, 986018, 986019, 986020
        };
        if (std::find(rendRanks.begin(), rendRanks.end(), info->Id) != rendRanks.end() &&
            info->Effects[EFFECT_1].Effect == 0)
        {
            SpellEffectInfo& strike = info->Effects[EFFECT_1];
            strike.Effect = SPELL_EFFECT_WEAPON_PERCENT_DAMAGE;
            strike.ApplyAuraName = SPELL_AURA_NONE;
            strike.BasePoints = 74;
            strike.DieSides = 1;
            strike.RealPointsPerLevel = 0.0f;
            strike.BonusMultiplier = 0.0f;
            strike.TargetA = SpellImplicitTargetInfo(TARGET_UNIT_TARGET_ENEMY);
            strike.TargetB = SpellImplicitTargetInfo(0);
            info->AttributesCu |= SPELL_ATTR0_CU_DIRECT_DAMAGE | SPELL_ATTR0_CU_NEGATIVE_EFF1;
        }
    }
};

class Area52EnrageMaulCleave final : public AllSpellScript
{
public:
    Area52EnrageMaulCleave() : AllSpellScript("Area52EnrageMaulCleave", {ALLSPELLHOOK_ON_BEFORE_EFFECTS}) { }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        if (!spell || !info || !AscensionFreePick::Applies(caster ? caster->ToPlayer() : nullptr) ||
            sSpellMgr->GetFirstSpellInChain(info->Id) != 6807 || !caster->HasAura(5229, caster->GetGUID()) ||
            spell->GetScriptValue(5229))
            return;
        Unit* primary = spell->m_targets.GetUnitTarget();
        if (!primary)
            return;
        spell->SetScriptValue(5229, 1);
        std::set<ObjectGuid> selected;
        for (TargetInfo const& target : *spell->GetUniqueTargetInfo())
            selected.insert(target.targetGUID);
        selected.insert(primary->GetGUID());
        std::list<Unit*> candidates;
        float const range = caster->GetVisibilityRange();
        Acore::AnyUnfriendlyUnitInObjectRangeCheck check(caster, caster, range);
        Acore::UnitListSearcher<Acore::AnyUnfriendlyUnitInObjectRangeCheck> searcher(caster, candidates, check);
        Cell::VisitObjects(caster, searcher, range);
        candidates.sort([caster](Unit* left, Unit* right)
            { return caster->GetDistance(left) < caster->GetDistance(right); });
        uint32 remaining = 2;
        for (Unit* candidate : candidates)
            if (candidate && selected.insert(candidate->GetGUID()).second && candidate->IsAlive() &&
                caster->IsValidAttackTarget(candidate) && caster->IsWithinMeleeRange(candidate) &&
                caster->IsWithinLOSInMap(candidate))
            {
                spell->AddUnitTargetForScript(candidate, 1);
                if (!--remaining)
                    break;
            }
    }
};

class Area52IronfurApplications final : public UnitScript
{
    static bool Applies(Unit* unit)
    {
        return AscensionFreePick::Applies(unit ? unit->ToPlayer() : nullptr);
    }

    static void Synchronize(Unit* unit)
    {
        if (!Applies(unit))
            return;
        uint32 count = 0;
        int32 remaining = 0;
        Aura* source = nullptr;
        for (auto const& entry : unit->GetAppliedAuras())
        {
            Aura* aura = entry.second->GetBase();
            if (aura->GetId() != 760101 || aura->GetCasterGUID() != unit->GetGUID() ||
                aura->IsRemoved() || entry.second->GetRemoveMode())
                continue;
            ++count;
            remaining = std::max(remaining, aura->GetDuration());
            source = aura;
        }
        Aura* total = unit->GetAura(760120, unit->GetGUID());
        bool const owned = total && (total->GetScriptValue(760120) ||
            (total->GetTriggeredByAuraSpellInfo() && total->GetTriggeredByAuraSpellInfo()->Id == 760101));
        if (!count || !unit->IsAlive() || !unit->IsInWorld())
        {
            if (owned)
                total->Remove();
            return;
        }
        if (total && !owned)
            return;
        if (!total)
        {
            unit->CastSpell(unit, 760120, true, nullptr, source->GetEffect(EFFECT_0));
            total = unit->GetAura(760120, unit->GetGUID());
            if (!total)
                return;
            total->SetScriptValue(760120, 1);
        }
        SpellInfo const* application = sSpellMgr->GetSpellInfo(760101);
        SpellInfo const* base = sSpellMgr->GetSpellInfo(760120);
        if (!application || !base)
            return;
        int64 const reduction = int64(base->Effects[EFFECT_0].CalcValue(unit)) +
            int64(application->Effects[EFFECT_0].CalcValue(unit)) * count;
        int64 const healing = int64(application->Effects[EFFECT_1].CalcValue(unit)) * count;
        if (AuraEffect* effect = total->GetEffect(EFFECT_0))
            effect->ChangeAmount(int32(std::clamp<int64>(reduction, -100, 0)));
        if (AuraEffect* effect = total->GetEffect(EFFECT_1))
            effect->ChangeAmount(int32(std::clamp<int64>(healing, 0, INT32_MAX)));
        total->SetMaxDuration(remaining);
        total->SetDuration(remaining);
    }

public:
    Area52IronfurApplications() : UnitScript("Area52IronfurApplications", true,
        {UNITHOOK_ON_AURA_APPLY, UNITHOOK_ON_AURA_REMOVE, UNITHOOK_ON_UNIT_UPDATE,
            UNITHOOK_ON_AFTER_AURA_EFFECT_CALCULATE_AMOUNT}) { }

    void OnAfterAuraEffectCalculateAmount(AuraEffect const* effect, Unit*, int32& amount) override
    {
        Aura* aura = effect ? effect->GetBase() : nullptr;
        if (!aura || aura->GetId() != 760101 || aura->GetType() != UNIT_AURA_TYPE)
            return;
        Unit* unit = aura->GetUnitOwner();
        if (!Applies(unit) || aura->GetCasterGUID() != unit->GetGUID())
            return;
        amount = 0;
        if (aura->GetApplicationOfTarget(unit->GetGUID()))
            Synchronize(unit);
    }

    void OnAuraApply(Unit* unit, Aura* aura) override
    {
        if (aura && aura->GetId() == 760101)
            Synchronize(unit);
    }

    void OnAuraRemove(Unit* unit, AuraApplication* application, AuraRemoveMode) override
    {
        if (application && application->GetBase()->GetId() == 760101)
            Synchronize(unit);
    }

    void OnUnitUpdate(Unit* unit, uint32) override
    {
        if (Applies(unit) && (unit->HasAura(760101) || unit->HasAura(760120)))
            Synchronize(unit);
    }
};

class spell_area52_feral_charge_critical final : public SpellScript
{
    PrepareSpellScript(spell_area52_feral_charge_critical);

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({16979, 949379, 949380});
    }

    void HandleAfterCast()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !player->HasActiveSpell(16979) ||
            GetSpellInfo()->Id != 16979 || GetSpell()->IsTriggered() ||
            (player->GetShapeshiftForm() != FORM_BEAR && player->GetShapeshiftForm() != FORM_DIREBEAR))
            return;
        player->CastSpell(player, 949379, true);
    }

    void Register() override
    {
        AfterCast += SpellCastFn(spell_area52_feral_charge_critical::HandleAfterCast);
    }
};
