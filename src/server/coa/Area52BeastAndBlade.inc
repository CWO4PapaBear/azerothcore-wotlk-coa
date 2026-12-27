namespace Area52BeastAndBlade
{
constexpr uint32 Enchant = 978237;
constexpr uint32 Pack = 979038;
constexpr uint32 Energy = 978838;
constexpr uint32 Agile = 300139;
constexpr uint32 Dispatch = 954553;
constexpr uint32 DoubleTeam = 978836;
constexpr uint32 DoubleMarker = 954625;
constexpr uint32 Finishers = 978832;
constexpr uint32 Tempest = 954809;
constexpr uint32 Claws = 300221;
constexpr uint32 ClawsCooldown = 300187;
constexpr uint32 Cleave = 300186;

struct CastState
{
    uint32 Pve = 0;
    uint32 Pvp = 0;
    bool EnergyPaid = false;
};

bool Special(SpellInfo const* info)
{
    if (!info || info->IsPassive())
        return false;
    SpellInfo const* modifier = sSpellMgr->GetSpellInfo(DoubleTeam);
    if (modifier &&
        info->SpellFamilyName == modifier->SpellFamilyName &&
        (info->SpellFamilyFlags & modifier->Effects[EFFECT_0].SpellClassMask))
        return true;
    SpellInfo const* bite = sSpellMgr->GetSpellInfo(54049);
    return bite && info->SpellFamilyName == bite->SpellFamilyName &&
        (info->SpellFamilyFlags & bite->SpellFamilyFlags);
}

bool Active(Player* player)
{
    return player && player->IsAlive() && AscensionFreePick::Applies(player) &&
        player->HasAura(Enchant) && AscensionMysticEnchant::GrantsActive(player, Enchant);
}

Pet* Beast(Player* player)
{
    Pet* pet = player ? player->GetPet() : nullptr;
    return Active(player) && pet && pet->IsAlive() && pet->getPetType() == HUNTER_PET &&
        pet->GetOwner() == player ? pet : nullptr;
}

bool MatchesMask(Player* player, SpellInfo const* info, uint32 helper)
{
    SpellInfo const* selector = sSpellMgr->GetSpellInfo(helper);
    if (!player || !info || !selector)
        return false;
    auto matches = [selector](SpellInfo const* entry)
    {
        return entry && entry->SpellFamilyName == selector->SpellFamilyName &&
            (entry->SpellFamilyFlags & selector->Effects[EFFECT_0].SpellClassMask);
    };
    if (matches(info))
        return true;
    for (uint32 id : player->GetSpellInteractionOrigins(info->Id))
        if (matches(sSpellMgr->GetSpellInfo(id)))
            return true;
    return false;
}

void Spend(Spell* spell, uint32 points)
{
    Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!points || !Beast(player) || spell->IsTriggered())
        return;
    SpellInfo const* info = spell->GetSpellInfo();
    if (!info->IsAffectingArea() && MatchesMask(player, info, Finishers))
    {
        if (roll_chance_i(20 * std::min(points, 5u)))
            player->CastSpell(player, DoubleTeam, true);
    }
    else if (player->MatchesSpellInteraction(info->Id, Tempest) && !player->HasAura(ClawsCooldown) &&
        roll_chance_i(20 * std::min(points, 5u)))
        player->CastSpell(player, ClawsCooldown, true);
}

void Begin(Spell* spell)
{
    Pet* pet = spell && spell->GetCaster() ? spell->GetCaster()->ToPet() : nullptr;
    Player* owner = pet ? pet->GetOwner() : nullptr;
    if (!pet || Beast(owner) != pet || spell->IsTriggered() || !Special(spell->GetSpellInfo()) ||
        spell->BeastAndBladeState)
        return;
    spell->BeastAndBladeState = std::make_shared<CastState>();
    if (Aura* buff = owner->GetAura(DoubleTeam, owner->GetGUID()))
    {
        if (AuraEffect const* effect = buff->GetEffect(EFFECT_0))
            spell->BeastAndBladeState->Pve = uint32(std::max(0, effect->GetAmount()));
        if (AuraEffect const* effect = buff->GetEffect(EFFECT_2))
            spell->BeastAndBladeState->Pvp = uint32(std::max(0, effect->GetAmount()));
        buff->ModStackAmount(-1);
        if (Aura* marker = pet->GetAura(DoubleMarker, owner->GetGUID()))
            marker->ModStackAmount(-1);
    }
}

uint32 Bonus(std::shared_ptr<CastState> const& state, Unit const* target, uint32 damage)
{
    if (!state || !target || !damage)
        return damage;
    uint32 const pct = target->IsCharmedOwnedByPlayerOrPlayer() ? state->Pvp : state->Pve;
    return uint32(std::min<uint64>(uint64(damage) * (100u + uint64(pct)) / 100u,
        std::numeric_limits<int32>::max()));
}

void PayEnergy(Unit* caster, std::shared_ptr<CastState> const& state, uint32 damage)
{
    Pet* pet = caster ? caster->ToPet() : nullptr;
    Player* owner = pet ? pet->GetOwner() : nullptr;
    if (!damage || !state || state->EnergyPaid || !pet || Beast(owner) != pet ||
        !pet->GetAura(Pack, owner->GetGUID()))
        return;
    state->EnergyPaid = true;
    pet->CastSpell(owner, Energy, true);
}

bool ComboBuilder(Player* player, SpellInfo const* info)
{
    if (!player || !info)
        return false;
    auto eligible = [](SpellInfo const* entry)
    {
        return entry && entry->SpellFamilyName == SPELLFAMILY_ROGUE &&
            entry->HasEffect(SPELL_EFFECT_ADD_COMBO_POINTS) && !entry->IsPassive();
    };
    if (eligible(info))
        return true;
    for (uint32 original : player->GetSpellInteractionOrigins(info->Id))
        if (eligible(sSpellMgr->GetSpellInfo(original)))
            return true;
    return false;
}

void Damage(Spell* spell, Unit* target, uint8 miss, uint32 damage)
{
    if (!spell || !target || miss != SPELL_MISS_NONE || !damage)
        return;
    Unit* caster = spell->GetCaster();
    Player* player = caster ? caster->ToPlayer() : nullptr;
    SpellInfo const* info = spell->GetSpellInfo();
    if (Pet* pet = Beast(player))
    {
        if (!spell->GetScriptValue(Pack) && ComboBuilder(player, info))
        {
            spell->SetScriptValue(Pack, 1);
            player->CastSpell(pet, Pack, true);
        }
        if (!spell->IsTriggered() && !spell->GetScriptValue(Agile) &&
            player->MatchesSpellInteraction(info->Id, Dispatch))
        {
            spell->SetScriptValue(Agile, 1);
            int32 amount = int32(std::max(0.0f, player->GetStat(STAT_AGILITY)) * 0.30f);
            player->CastCustomSpell(pet, Agile, &amount, nullptr, nullptr, true);
        }
        return;
    }
    PayEnergy(caster, spell->BeastAndBladeState, damage);
}

void Synchronize(Player* player)
{
    if (!player || !AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player) || Active(player))
        return;
    if (Pet* pet = player->GetPet())
        for (uint32 id : {Pack, Agile, DoubleMarker, Claws})
            pet->RemoveAurasDueToSpell(id, player->GetGUID());
    player->RemoveAurasDueToSpell(DoubleTeam, player->GetGUID());
}
}

bool AscensionMysticEnchant::BeastAndBladePet(Unit const* unit)
{
    Pet const* pet = unit && unit->IsPet() ? static_cast<Pet const*>(unit) : nullptr;
    Player* owner = pet ? pet->GetOwner() : nullptr;
    return pet && Area52BeastAndBlade::Beast(owner) == pet;
}

void AscensionMysticEnchant::BeastAndBladeComboSpent(Spell* spell, uint32 points)
{
    Area52BeastAndBlade::Spend(spell, points);
}

uint32 AscensionMysticEnchant::BeastAndBladePeriodicBonus(Aura const* aura, Unit const* target, uint32 damage)
{
    return Area52BeastAndBlade::Bonus(aura && aura->GetType() != UNIT_AURA_TYPE ?
        aura->BeastAndBladeState : nullptr, target, damage);
}

void AscensionMysticEnchant::BeastAndBladeCaptureAura(Spell* spell, Aura* aura)
{
    if (!spell || !aura)
        return;
    aura->BeastAndBladeState = spell->BeastAndBladeState;
    if (!aura->BeastAndBladeState || aura->GetType() != UNIT_AURA_TYPE)
        return;
    for (uint8 index = 0; index < MAX_SPELL_EFFECTS; ++index)
        if (AuraEffect* effect = aura->GetEffect(index))
            if (effect->GetAuraType() == SPELL_AURA_PERIODIC_DAMAGE ||
                effect->GetAuraType() == SPELL_AURA_PERIODIC_LEECH)
            {
                int32 const amount = effect->CalculateAmount(spell->GetCaster());
                effect->ChangeAmount(amount > 0 ? int32(Area52BeastAndBlade::Bonus(
                    aura->BeastAndBladeState, aura->GetUnitOwner(), amount)) : amount);
                effect->SetCanBeRecalculated(false);
            }
}

void AscensionMysticEnchant::BeastAndBladePeriodicHit(Aura const* aura, Unit* caster, uint32 damage)
{
    if (aura)
        Area52BeastAndBlade::PayEnergy(caster, aura->BeastAndBladeState, damage);
}

class area52_beast_and_blade_casts : public AllSpellScript
{
public:
    area52_beast_and_blade_casts() : AllSpellScript("area52_beast_and_blade_casts",
        {ALLSPELLHOOK_ON_HIT_RESULT, ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_CALCULATED_TARGET}) { }

    void OnSpellBeforeEffects(Spell* spell, Unit*, SpellInfo const*) override
    {
        Area52BeastAndBlade::Begin(spell);
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& result) override
    {
        if (result.damage > 0)
            result.damage = int32(Area52BeastAndBlade::Bonus(spell->BeastAndBladeState, target, result.damage));
        if (result.damageBeforeTakenMods > 0)
            result.damageBeforeTakenMods = int32(Area52BeastAndBlade::Bonus(
                spell->BeastAndBladeState, target, result.damageBeforeTakenMods));
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        Area52BeastAndBlade::Damage(spell, target, miss, damage);
    }
};

class aura_area52_crimson_claws : public AuraScript
{
    PrepareAuraScript(aura_area52_crimson_claws);

    bool Check(ProcEventInfo& event)
    {
        Pet* pet = GetTarget()->ToPet();
        return pet && Area52BeastAndBlade::Beast(pet->GetOwner()) == pet &&
            event.GetActor() == pet && event.GetDamageInfo() && event.GetDamageInfo()->GetDamage() &&
            !event.GetSpellInfo() && (event.GetTypeMask() & PROC_FLAG_DONE_MELEE_AUTO_ATTACK);
    }

    void Proc(AuraEffect const* effect, ProcEventInfo& event)
    {
        PreventDefaultAction();
        if (!Check(event))
            return;
        Unit* pet = GetTarget();
        Unit* primary = event.GetActionTarget();
        int32 damage = int32(std::min<uint64>(uint64(event.GetDamageInfo()->GetDamage()) / 5u,
            std::numeric_limits<int32>::max()));
        if (!damage)
            return;
        std::list<Unit*> candidates;
        Acore::AnyUnfriendlyUnitInObjectRangeCheck check(pet, pet, 8.0f);
        Acore::UnitListSearcher<Acore::AnyUnfriendlyUnitInObjectRangeCheck> searcher(pet, candidates, check);
        Cell::VisitObjects(pet, searcher, 8.0f);
        candidates.remove_if([pet, primary](Unit* unit)
        {
            return !unit || unit == primary || !unit->IsAlive() || pet->GetExactDist(unit) > 8.0f ||
                !pet->IsValidAttackTarget(unit) || !pet->IsWithinLOSInMap(unit);
        });
        candidates.sort([pet](Unit* left, Unit* right)
        {
            float const a = pet->GetExactDist(left);
            float const b = pet->GetExactDist(right);
            return a != b ? a < b : left->GetGUID() < right->GetGUID();
        });
        uint32 count = 0;
        for (Unit* target : candidates)
        {
            if (count++ == 5)
                break;
            pet->CastCustomSpell(target, Area52BeastAndBlade::Cleave, &damage, nullptr, nullptr, true,
                nullptr, effect);
        }
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_crimson_claws::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_crimson_claws::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class area52_beast_and_blade_metadata : public GlobalScript
{
public:
    area52_beast_and_blade_metadata() : GlobalScript("area52_beast_and_blade_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (info->Id != Area52BeastAndBlade::Cleave || !Area52MysticRealm::UsesFreePickEngine())
            return;
        info->Attributes &= ~SPELL_ATTR0_PASSIVE;
        info->AttributesEx2 |= SPELL_ATTR2_CANT_CRIT;
        info->AttributesEx3 |= SPELL_ATTR3_IGNORE_CASTER_MODIFIERS;
        info->AttributesEx4 |= SPELL_ATTR4_IGNORE_DAMAGE_TAKEN_MODIFIERS;
        info->AttributesEx6 |= SPELL_ATTR6_IGNORE_CASTER_DAMAGE_MODIFIERS;
        info->AttributesCu &= ~SPELL_ATTR0_CU_POSITIVE;
        info->AttributesCu |= SPELL_ATTR0_CU_IGNORE_ARMOR | SPELL_ATTR0_CU_NEGATIVE_EFF0;
        info->DurationEntry = nullptr;
        info->ProcFlags = 0;
        info->SpellFamilyName = SPELLFAMILY_GENERIC;
        info->SpellFamilyFlags = flag96(0, 0, 0);
        info->DmgClass = SPELL_DAMAGE_CLASS_MAGIC;
        info->Effects[EFFECT_0].Effect = SPELL_EFFECT_SCHOOL_DAMAGE;
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_NONE;
        info->Effects[EFFECT_0].TriggerSpell = 0;
        info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_TARGET_ENEMY);
        info->Effects[EFFECT_0].TargetB = SpellImplicitTargetInfo(0);
        info->Effects[EFFECT_0].BasePoints = 0;
        info->Effects[EFFECT_0].DieSides = 0;
        info->Effects[EFFECT_0].BonusMultiplier = 0;
        info->Effects[EFFECT_0].DamageMultiplier = 1;
        info->Effects[EFFECT_0].MiscValue = 0;
        info->Effects[EFFECT_0].MiscValueB = 0;
        info->Effects[EFFECT_0].PointsPerComboPoint = 0;
        info->Effects[EFFECT_0].RealPointsPerLevel = 0;
        info->Effects[EFFECT_0].SpellClassMask = flag96(0, 0, 0);
    }
};

bool HasArea52BeastAndBladeHandlers()
{
    using namespace Area52BeastAndBlade;
    for (uint32 id : {Enchant, Pack, Energy, Agile, DoubleTeam, DoubleMarker, Finishers,
        Claws, ClawsCooldown, Cleave, Dispatch, Tempest})
        if (!sSpellMgr->GetSpellInfo(id))
            return false;
    return sSpellMgr->GetSpellInfo(Cleave)->Effects[EFFECT_0].Effect == SPELL_EFFECT_SCHOOL_DAMAGE &&
        sSpellMgr->GetSpellInfo(Claws)->ProcFlags == PROC_FLAG_DONE_MELEE_AUTO_ATTACK &&
        HasArea52LocustHandler(Claws, "aura_area52_crimson_claws", true);
}

class area52_beast_and_blade_periodic : public UnitScript
{
public:
    area52_beast_and_blade_periodic() : UnitScript("area52_beast_and_blade_periodic", true,
        {UNITHOOK_ON_PERIODIC_DAMAGE_RESULT}) { }

    void OnPeriodicDamageResult(Unit* target, Unit* caster, uint32 damage, SpellInfo const* info) override
    {
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!target || !damage || !Area52BeastAndBlade::ComboBuilder(player, info))
            return;
        if (Pet* pet = Area52BeastAndBlade::Beast(player))
            player->CastSpell(pet, Area52BeastAndBlade::Pack, true);
    }
};
