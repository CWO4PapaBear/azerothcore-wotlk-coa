namespace Area52BeastCleave
{
constexpr uint32 Enchant = 965288;
constexpr uint32 Cleave = 954582;
constexpr uint32 CleaveDamage = 984838;
constexpr uint32 Sicem = 984837;
constexpr uint32 SicemDamage = 984836;
constexpr uint32 ExecutePermission = 984839;
constexpr uint32 FrenzyShot = 954587;
constexpr uint32 KillShot = 53351;
constexpr uint32 MultiShot = 2643;
constexpr uint32 CastHandled = 0xA520A101;

Unit* ActivePet(Player* owner)
{
    if (!owner || !AscensionFreePick::Applies(owner) || !owner->IsInWorld())
        return nullptr;
    Unit* pet = owner->GetGuardianPet();
    return pet && pet->IsAlive() && pet->IsInWorld() && pet->GetOwnerGUID() == owner->GetGUID() ? pet : nullptr;
}

Pet* Beast(Player* owner)
{
    if (!owner || !AscensionFreePick::Applies(owner) || !owner->IsInWorld() || owner->GetLevel() < 24)
        return nullptr;
    Pet* pet = owner->GetPet();
    return pet && pet->IsAlive() && pet->IsInWorld() && pet->GetOwnerGUID() == owner->GetGUID() &&
        pet->GetCreatureType() == CREATURE_TYPE_BEAST ? pet : nullptr;
}

bool Legendary(Player* owner)
{
    return owner && AscensionFreePick::Applies(owner) && owner->HasAura(Enchant) &&
        AscensionMysticEnchant::GrantsActive(owner, Enchant);
}

bool AuthorizedHelper(Player* owner, uint32 spell)
{
    return owner && AscensionFreePick::Applies(owner) &&
        (Legendary(owner) || AscensionMysticEnchant::HasIndependentGrant(owner, spell, Enchant));
}

bool PermissionAffectsSpell(AuraEffect const* effect, SpellInfo const* spell)
{
    if (!effect || effect->GetId() != ExecutePermission || !spell || effect->GetBase()->GetType() != UNIT_AURA_TYPE)
        return false;
    Player* owner = effect->GetBase()->GetUnitOwner()->ToPlayer();
    return owner && owner->IsInWorld() && AuthorizedHelper(owner, ExecutePermission) &&
        effect->GetCasterGUID() == owner->GetGUID() &&
        owner->MatchesSpellInteraction(spell->Id, KillShot);
}

bool PetAuto(Player* owner, Unit* pet, ProcEventInfo& event)
{
    DamageInfo* damage = event.GetDamageInfo();
    return ActivePet(owner) == pet && event.GetActor() == pet && damage && damage->GetDamage() &&
        !damage->GetSpellInfo() && (event.GetTypeMask() & PROC_FLAG_DONE_MELEE_AUTO_ATTACK) &&
        damage->GetVictim() && damage->GetVictim() != pet;
}

bool PetAttack(Player* owner, Unit* pet, ProcEventInfo& event)
{
    DamageInfo* damage = event.GetDamageInfo();
    if (ActivePet(owner) != pet || event.GetActor() != pet || !damage || !damage->GetDamage() ||
        damage->GetDamageType() == DOT || !damage->GetVictim() || damage->GetVictim() == pet)
        return false;
    if (!damage->GetSpellInfo())
        return (event.GetTypeMask() & PROC_FLAG_DONE_MELEE_AUTO_ATTACK) != 0;
    Spell const* cast = event.GetProcSpell();
    return cast && !cast->IsTriggered() && damage->GetSpellInfo()->Id != SicemDamage &&
        damage->GetSpellInfo()->Id != CleaveDamage;
}

void RemoveLegendaryState(Player* owner)
{
    if (!owner)
        return;
    if (!AscensionMysticEnchant::HasIndependentGrant(owner, ExecutePermission, Enchant))
        owner->RemoveAurasDueToSpell(ExecutePermission, owner->GetGUID());
    if (Unit* pet = owner->GetGuardianPet())
        if (!AscensionMysticEnchant::HasIndependentGrant(owner, Sicem, Enchant))
            pet->RemoveAurasDueToSpell(Sicem, owner->GetGUID());
}

void Synchronize(Player* owner)
{
    if (!owner || !AscensionFreePick::Applies(owner) || !owner->IsInWorld())
        return;
    if (!Legendary(owner))
        RemoveLegendaryState(owner);
    if (!Beast(owner))
        if (Pet* pet = owner->GetPet())
            pet->RemoveAurasDueToSpell(Cleave, owner->GetGUID());
}

void Configure(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine())
        return;
    if (info->Id == Cleave || info->Id == Sicem)
    {
        info->Effects[EFFECT_0].Effect = SPELL_EFFECT_APPLY_AURA;
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_PROC_TRIGGER_SPELL;
        info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_TARGET_ALLY);
        info->Effects[EFFECT_0].TargetB = SpellImplicitTargetInfo(0);
        info->Effects[EFFECT_0].TriggerSpell = info->Id == Cleave ? CleaveDamage : SicemDamage;
        info->Effects[EFFECT_0].BasePoints = info->Id == Cleave ? 7499 : -1;
        info->Effects[EFFECT_0].DieSides = 1;
        info->Effects[EFFECT_1].Effect = 0;
        info->Effects[EFFECT_2].Effect = 0;
        info->DurationEntry = sSpellDurationStore.LookupEntry(35);
        info->ProcFlags = PROC_FLAG_DONE_MELEE_AUTO_ATTACK;
        if (info->Id == Sicem)
            info->ProcFlags |= PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS | PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS |
                PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG | PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG;
        info->ProcChance = 100;
        info->ProcCharges = 0;
        info->StackAmount = 0;
    }
    if (info->Id == ExecutePermission)
    {
        info->Effects[EFFECT_0].Effect = SPELL_EFFECT_APPLY_AURA;
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_ABILITY_IGNORE_AURASTATE;
        info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_CASTER);
        info->Effects[EFFECT_0].TargetB = SpellImplicitTargetInfo(0);
        info->Effects[EFFECT_0].SpellClassMask = flag96(0, 0x800000, 0);
        info->Effects[EFFECT_0].TriggerSpell = 0;
        info->Effects[EFFECT_0].BasePoints = 0;
        info->Effects[EFFECT_0].DieSides = 1;
        info->Effects[EFFECT_1].Effect = 0;
        info->Effects[EFFECT_2].Effect = 0;
        info->DurationEntry = sSpellDurationStore.LookupEntry(21);
        info->SpellFamilyName = SPELLFAMILY_HUNTER;
        info->SpellFamilyFlags = flag96(0, 0, 0);
        info->ProcFlags = 0;
        info->ProcCharges = 0;
        info->StackAmount = 0;
        info->RecoveryTime = 0;
        info->CategoryRecoveryTime = 0;
    }
    if (info->Id == CleaveDamage)
    {
        info->Effects[EFFECT_0].Effect = SPELL_EFFECT_SCHOOL_DAMAGE;
        info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_TARGET_ENEMY);
        info->Effects[EFFECT_0].TargetB = SpellImplicitTargetInfo(0);
        info->Effects[EFFECT_0].BasePoints = 0;
        info->Effects[EFFECT_0].DieSides = 1;
        info->Effects[EFFECT_0].BonusMultiplier = 0.0f;
        info->Effects[EFFECT_0].TriggerSpell = 0;
        info->Effects[EFFECT_1].Effect = 0;
        info->Effects[EFFECT_2].Effect = 0;
        info->SpellFamilyName = SPELLFAMILY_GENERIC;
        info->SpellFamilyFlags = flag96(0, 0, 0);
        info->AttributesEx2 |= SPELL_ATTR2_CANT_CRIT;
        info->AttributesEx3 |= SPELL_ATTR3_IGNORE_CASTER_MODIFIERS | SPELL_ATTR3_ALWAYS_HIT;
        info->AttributesEx4 &= ~SPELL_ATTR4_IGNORE_DAMAGE_TAKEN_MODIFIERS;
        info->RangeEntry = sSpellRangeStore.LookupEntry(13);
        info->MaxAffectedTargets = 1;
    }
}

bool Bound(uint32 id, char const* name)
{
    std::list<AuraScript*> scripts;
    sScriptMgr->CreateAuraScripts(id, scripts);
    bool bound = false;
    for (AuraScript* script : scripts)
    {
        bound |= *script->_GetScriptName() == name;
        delete script;
    }
    return bound;
}

bool Ready()
{
    SpellInfo const* permission = sSpellMgr->GetSpellInfo(ExecutePermission);
    SpellInfo const* damage = sSpellMgr->GetSpellInfo(CleaveDamage);
    return permission && permission->Effects[EFFECT_0].ApplyAuraName == SPELL_AURA_ABILITY_IGNORE_AURASTATE &&
        damage && damage->Effects[EFFECT_0].Effect == SPELL_EFFECT_SCHOOL_DAMAGE &&
        sSpellMgr->GetSpellInfo(SicemDamage) && sSpellMgr->GetSpellInfo(MultiShot) &&
        sSpellMgr->GetSpellInfo(FrenzyShot) && sSpellMgr->GetSpellInfo(KillShot) &&
        sSpellMgr->GetSpellProcEntry(Cleave) && sSpellMgr->GetSpellProcEntry(Sicem) &&
        Bound(Cleave, "aura_area52_beast_cleave") && Bound(Sicem, "aura_area52_sicem");
}
}

class area52_beast_cleave_casts : public AllSpellScript
{
public:
    area52_beast_cleave_casts() : AllSpellScript("area52_beast_cleave_casts",
        {ALLSPELLHOOK_ON_CAST, ALLSPELLHOOK_ON_BEFORE_EFFECTS}) { }

    void OnSpellCast(Spell* spell, Unit* caster, SpellInfo const* info, bool) override
    {
        using namespace Area52BeastCleave;
        Player* owner = caster ? caster->ToPlayer() : nullptr;
        if (!spell || spell->IsTriggered() || !owner || !AscensionFreePick::Applies(owner) ||
            spell->GetScriptValue(CastHandled))
            return;
        spell->SetScriptValue(CastHandled, 1);
        if (owner->MatchesSpellInteraction(info->Id, MultiShot))
            if (Pet* pet = Beast(owner))
            {
                int32 const amount = AuthorizedHelper(owner, Sicem) &&
                    pet->HasAura(Sicem, owner->GetGUID()) ? 11250 : 7500;
                owner->CastCustomSpell(Cleave, SPELLVALUE_BASE_POINT0, amount, pet, true);
            }
        if (!Legendary(owner))
            return;
        if (owner->MatchesSpellInteraction(info->Id, FrenzyShot))
            owner->CastSpell(owner, ExecutePermission, true);
        if (owner->MatchesSpellInteraction(info->Id, KillShot))
            if (Unit* pet = ActivePet(owner))
                owner->CastSpell(pet, Sicem, true);
    }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52BeastCleave;
        Player* owner = caster ? caster->ToPlayer() : nullptr;
        if (!spell || spell->IsTriggered() || !AuthorizedHelper(owner, ExecutePermission) ||
            !owner->MatchesSpellInteraction(info->Id, KillShot) ||
            !owner->HasAura(ExecutePermission, owner->GetGUID()))
            return;
        owner->RemoveAurasDueToSpell(ExecutePermission, owner->GetGUID());
        if (Unit* target = spell->m_targets.GetUnitTarget(); target && target->HealthBelowPct(20))
            for (auto const& [rank, state] : owner->GetSpellMap())
                if (owner->MatchesSpellInteraction(rank, KillShot))
                    owner->RemoveSpellCooldown(rank, true);
    }
};

class aura_area52_beast_cleave : public AuraScript
{
    PrepareAuraScript(aura_area52_beast_cleave);

    bool Load() override
    {
        return AscensionFreePick::Applies(GetCaster() ? GetCaster()->ToPlayer() : nullptr);
    }

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({Area52BeastCleave::CleaveDamage});
    }

    bool Check(ProcEventInfo& event)
    {
        Player* owner = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        return Area52BeastCleave::Beast(owner) == GetTarget() &&
            Area52BeastCleave::PetAuto(owner, GetTarget(), event);
    }

    void Proc(AuraEffect const* effect, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Unit* pet = GetTarget();
        DamageInfo* hit = event.GetDamageInfo();
        std::list<Unit*> nearby;
        Acore::AnyUnfriendlyNoTotemUnitInObjectRangeCheck check(pet, pet, 10.0f);
        Acore::UnitListSearcher<Acore::AnyUnfriendlyNoTotemUnitInObjectRangeCheck> search(pet, nearby, check);
        Cell::VisitObjects(pet, search, 10.0f);
        std::vector<ObjectGuid> targets;
        for (Unit* target : nearby)
            if (target != hit->GetVictim() && target->IsAlive() && pet->IsValidAttackTarget(target) &&
                pet->IsWithinLOSInMap(target))
                targets.push_back(target->GetGUID());
        uint64 const scaled = uint64(hit->GetDamageBeforeTakenMods()) *
            uint32(std::clamp(effect->GetAmount(), 0, 11250)) / 10000;
        int32 const damage = int32(std::min<uint64>(scaled, std::numeric_limits<int32>::max()));
        if (!damage)
            return;
        for (ObjectGuid guid : targets)
            if (Unit* target = ObjectAccessor::GetUnit(*pet, guid); target && target->IsAlive())
                pet->CastCustomSpell(Area52BeastCleave::CleaveDamage, SPELLVALUE_BASE_POINT0,
                    damage, target, true);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_beast_cleave::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_beast_cleave::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class aura_area52_sicem : public AuraScript
{
    PrepareAuraScript(aura_area52_sicem);

    bool Load() override
    {
        return AscensionFreePick::Applies(GetCaster() ? GetCaster()->ToPlayer() : nullptr);
    }

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({Area52BeastCleave::SicemDamage});
    }

    bool Check(ProcEventInfo& event)
    {
        Player* owner = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        return Area52BeastCleave::AuthorizedHelper(owner, Area52BeastCleave::Sicem) &&
            Area52BeastCleave::PetAttack(owner, GetTarget(), event);
    }

    void Proc(AuraEffect const*, ProcEventInfo& event)
    {
        PreventDefaultAction();
        Unit* pet = GetTarget();
        Unit* target = event.GetDamageInfo()->GetVictim();
        Remove();
        if (target->IsAlive())
            pet->CastSpell(target, Area52BeastCleave::SicemDamage, true);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_sicem::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_sicem::Proc, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};
