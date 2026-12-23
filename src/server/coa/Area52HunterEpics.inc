namespace Area52HunterEpics
{
void FetchHit(Spell*, Unit*, uint8, uint32);
void BeastHit(Spell*, Unit*, uint8, uint32, bool);
void ConfigureBeast(SpellInfo*);
bool BeastReady();
extern bool BeastCallbacksRegistered;
void SyncHunt(Player*, Unit*);
void ConfigurePet(SpellInfo*);
bool PetReady(uint32);
constexpr uint32 Spot = 983730;
constexpr uint32 Opening = 983738;
constexpr uint32 KillShot = 53351;

bool Active(Player* owner, uint32 enchant)
{
    return owner && AscensionFreePick::Applies(owner) && owner->IsInWorld() &&
        AscensionMysticEnchant::CollectionLoaded(owner) && owner->HasAura(enchant, owner->GetGUID()) &&
        AscensionMysticEnchant::GrantsActive(owner, enchant);
}

bool HunterAbility(Player* owner, SpellInfo const* info)
{
    if (!owner || !info || info->IsPassive() || info->IsAutoRepeatRangedSpell())
        return false;
    if (info->SpellFamilyName == SPELLFAMILY_HUNTER)
        return true;
    for (uint32 origin : owner->GetSpellInteractionOrigins(info->Id))
        if (SpellInfo const* base = sSpellMgr->GetSpellInfo(origin))
            if (base->SpellFamilyName == SPELLFAMILY_HUNTER && !base->IsPassive() &&
                !base->IsAutoRepeatRangedSpell())
                return true;
    return false;
}

bool OpeningAuthorized(Player* owner)
{
    return owner && AscensionFreePick::Applies(owner) && owner->IsInWorld() &&
        (Active(owner, Spot) || AscensionMysticEnchant::HasIndependentGrant(owner, Opening, Spot));
}

bool SpotPermission(AuraEffect const* effect, SpellInfo const* info)
{
    if (!effect || !info || effect->GetId() != Opening || effect->GetBase()->GetType() != UNIT_AURA_TYPE)
        return false;
    Player* owner = effect->GetBase()->GetUnitOwner()->ToPlayer();
    return OpeningAuthorized(owner) && effect->GetCasterGUID() == owner->GetGUID() &&
        owner->MatchesSpellInteraction(info->Id, KillShot);
}

void SpotHit(Spell* spell, Unit* target, uint8 miss, uint32 damage)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Active(owner, Spot) || !owner->IsAlive() || spell->IsTriggered() || !target || target == owner ||
        miss != SPELL_MISS_NONE || !damage || !HunterAbility(owner, spell->GetSpellInfo()))
        return;
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Spot);
    if (root && roll_chance_f(root->ProcChance))
        owner->CastSpell(owner, Opening, true);
}

void SpotDamage(Spell* spell, Unit* target, TargetInfo& hit)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Active(owner, Spot) || !target || !target->HealthBelowPct(35) || hit.damage <= 0 ||
        !owner->MatchesSpellInteraction(spell->GetSpellInfo()->Id, KillShot))
        return;
    if (AuraEffect const* bonus = owner->GetAuraEffect(Spot, EFFECT_2, owner->GetGUID()))
    {
        AddPct(hit.damage, bonus->GetAmount());
        AddPct(hit.damageBeforeTakenMods, bonus->GetAmount());
        AddPct(hit.area52AgilityCriticalDamage, bonus->GetAmount());
    }
}

void SpotGcd(Spell* spell, int32& duration)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!OpeningAuthorized(owner) || spell->IsTriggered() ||
        !owner->MatchesSpellInteraction(spell->GetSpellInfo()->Id, KillShot))
        return;
    if (AuraEffect const* opening = owner->GetAuraEffect(Opening, EFFECT_1, owner->GetGUID()))
        AddPct(duration, opening->GetAmount());
}

void SpotConsume(Spell* spell)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (OpeningAuthorized(owner) && !spell->IsTriggered() &&
        owner->MatchesSpellInteraction(spell->GetSpellInfo()->Id, KillShot))
        owner->RemoveAurasDueToSpell(Opening, owner->GetGUID());
}

void Synchronize(Player* owner)
{
    Area52TrickShots::Synchronize(owner);
    if (!owner || !AscensionFreePick::Applies(owner) || !owner->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(owner))
        return;
    if (Unit* pet = owner->GetGuardianPet())
        SyncHunt(owner, pet);
    if (Unit* charm = owner->GetCharm())
        SyncHunt(owner, charm);
    if (!Active(owner, Spot) && !AscensionMysticEnchant::HasIndependentGrant(owner, Opening, Spot))
        owner->RemoveAurasDueToSpell(Opening, owner->GetGUID());
}

void Configure(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine())
        return;
    if (info->Id == Spot)
    {
        info->ProcFlags = 0;
        for (auto& effect : info->Effects)
        {
            effect.ApplyAuraName = SPELL_AURA_DUMMY;
            effect.TriggerSpell = 0;
        }
    }
    if (info->Id == Opening)
    {
        info->ProcFlags = 0;
        info->ProcCharges = 0;
        info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
    }
}

bool Ready(uint32 enchant)
{
    if (enchant == 983035)
        return BeastReady();
    if (enchant != Spot)
        return PetReady(enchant);
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Spot);
    SpellInfo const* opening = sSpellMgr->GetSpellInfo(Opening);
    return root && !root->ProcFlags && root->Effects[EFFECT_2].IsAura(SPELL_AURA_DUMMY) &&
        root->ProcChance > 0 && opening && !opening->ProcCharges &&
        opening->Effects[EFFECT_0].IsAura(SPELL_AURA_ABILITY_IGNORE_AURASTATE) &&
        opening->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) && sSpellMgr->GetSpellInfo(KillShot);
}
}

class area52_hunter_epic_casts : public AllSpellScript
{
public:
    area52_hunter_epic_casts() : AllSpellScript("area52_hunter_epic_casts",
        {ALLSPELLHOOK_ON_HIT_RESULT, ALLSPELLHOOK_ON_CALCULATED_TARGET,
            ALLSPELLHOOK_ON_GLOBAL_COOLDOWN, ALLSPELLHOOK_ON_BEFORE_EFFECTS})
    {
        Area52HunterEpics::BeastCallbacksRegistered = true;
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool critical) override
    {
        Area52HunterEpics::SpotHit(spell, target, miss, damage);
        Area52HunterEpics::FetchHit(spell, target, miss, damage);
        Area52HunterEpics::BeastHit(spell, target, miss, damage, critical);
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& hit) override
    {
        Area52HunterEpics::SpotDamage(spell, target, hit);
    }

    void OnSpellGlobalCooldown(Spell* spell, int32& duration) override
    {
        Area52HunterEpics::SpotGcd(spell, duration);
    }

    void OnSpellBeforeEffects(Spell* spell, Unit*, SpellInfo const*) override
    {
        Area52HunterEpics::SpotConsume(spell);
    }
};

class area52_hunter_epic_metadata : public GlobalScript
{
public:
    area52_hunter_epic_metadata() : GlobalScript("area52_hunter_epic_metadata") { }
    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        Area52HunterEpics::Configure(info);
        Area52HunterEpics::ConfigurePet(info);
        Area52HunterEpics::ConfigureBeast(info);
    }
};
