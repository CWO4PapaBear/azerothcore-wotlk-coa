namespace Area52WrathPetEffects
{
namespace
{
constexpr uint32 PetWrath = 965289;
constexpr uint32 OwnerWrath = 984416;
constexpr uint32 BestialWrath = 19574;
constexpr uint32 BeastWithin = 34471;
constexpr uint32 BeastWithinFirst = 34692;
constexpr uint32 BeastWithinLast = 834692;
constexpr uint32 SpecialAttackModifier = 983874;
constexpr uint32 Bloodshed = 984818;
constexpr uint32 SourceKey = 0xA52B0001;
constexpr uint32 ParentKey = 0xA52B0002;
constexpr uint32 ActivatedKey = 0xA52B0003;
thread_local bool ActivatingWrath = false;
thread_local uint64 ActiveSource = 0;

class ActivationScope
{
public:
    ActivationScope() : Previous(ActivatingWrath) { ActivatingWrath = true; }
    ~ActivationScope() { ActivatingWrath = Previous; }
private:
    bool Previous;
};

class GrantScope
{
public:
    explicit GrantScope(uint64 source) : Previous(ActiveSource)
    {
        ActiveSource = source;
    }

    ~GrantScope()
    {
        ActiveSource = Previous;
    }

private:
    uint64 Previous;
};

Player* SourceOwner(Aura const* source, Unit* pet, bool apply)
{
    if (!source || !pet)
        return nullptr;
    Unit* caster = source->GetCaster();
    Player* player = caster ? caster->ToPlayer() : nullptr;
    if (!player && pet->GetOwner())
        player = pet->GetOwner()->ToPlayer();
    if (!AscensionFreePick::Applies(player))
        return nullptr;
    if (apply && (player->GetPet() != pet || pet->GetOwnerGUID() != player->GetGUID() || !pet->IsAlive()))
        return nullptr;
    return player;
}

bool HasAuthorizedRank(Player const* player, uint32 rank)
{
    return player && player->HasSpell(rank) && AscensionFreePick::IsTalentRank(player, rank) &&
        AscensionFreePick::CanLearnSpell(player, rank, false, false);
}

void GrantOwnerRage(Aura* source, Player* owner, uint32 spell)
{
    uint64 const sequence = source->GetApplySequence();
    Aura* existing = owner->GetAura(spell, owner->GetGUID());
    if (existing && existing->GetScriptValue(SourceKey) != sequence)
        return;
    GrantScope scope(sequence);
    owner->CastSpell(owner, spell, true, nullptr, source->GetEffect(EFFECT_0));
    if (Aura* granted = owner->GetAura(spell, owner->GetGUID()))
    {
        granted->SetScriptValue(SourceKey, sequence);
        granted->SetScriptValue(ParentKey, source->GetId() == PetWrath && !ActivatingWrath ? 0 : source->GetId());
        source->SetScriptValue(spell, granted->GetApplySequence());
        if (AscensionMysticEnchant::GrantsActive(owner, 965288))
            owner->CastSpell(owner, 983871, true, nullptr, source->GetEffect(EFFECT_0));
    }
}

void RemoveOwnerRage(Aura* source, Player* owner, uint32 spell)
{
    if (Aura* granted = owner->GetAura(spell, owner->GetGUID()); granted &&
        granted->GetScriptValue(SourceKey) == source->GetApplySequence() &&
        granted->GetApplySequence() == source->GetScriptValue(spell))
        owner->RemoveAurasDueToSpell(spell, owner->GetGUID());
    source->SetScriptValue(spell, 0);
}
}

bool IsTransientGrant(Aura const* aura)
{
    if (!aura)
        return false;
    Unit* caster = aura->GetCaster();
    if (!AscensionFreePick::Applies(caster ? caster->ToPlayer() : nullptr))
        return false;
    if (aura->GetId() == PetWrath)
        return aura->GetScriptValue(ActivatedKey) != 0;
    return (aura->GetId() == BeastWithin || aura->GetId() == OwnerWrath) &&
        aura->GetScriptValue(SourceKey) != 0;
}

void OnDurationChange(Aura* aura)
{
    if (aura && aura->GetId() == PetWrath && aura->GetScriptValue(ActivatedKey) && !ActivatingWrath)
    {
        aura->SetScriptValue(ActivatedKey, 0);
        if (Unit* caster = aura->GetCaster())
            if (Aura* granted = caster->GetAura(OwnerWrath, caster->GetGUID()); granted &&
                granted->GetScriptValue(SourceKey) == aura->GetApplySequence())
                granted->SetScriptValue(SourceKey, 0);
    }
    if (!aura || (aura->GetId() != OwnerWrath && aura->GetId() != BeastWithin))
        return;
    if (uint64 source = aura->GetScriptValue(SourceKey); source && source != ActiveSource)
        aura->SetScriptValue(SourceKey, 0);
}

bool HandleRage(Aura* source, Unit* pet, bool apply, bool onReapply)
{
    if (!source || (source->GetId() != PetWrath && source->GetId() != BestialWrath))
        return false;
    Player* owner = SourceOwner(source, pet, false);
    if (!owner)
        return false;
    if (apply && !SourceOwner(source, pet, true))
        return true;
    if (!apply && onReapply)
        return true;
    uint32 const rage = source->GetId() == PetWrath ? OwnerWrath : BeastWithin;
    if (!apply)
    {
        RemoveOwnerRage(source, owner, rage);
        return true;
    }
    uint32 chance = HasAuthorizedRank(owner, BeastWithinLast) ? 100 :
        source->GetId() == BestialWrath && HasAuthorizedRank(owner, BeastWithinFirst) ? 50 : 0;
    if (chance && roll_chance_i(chance))
        GrantOwnerRage(source, owner, rage);
    if (source->GetId() == PetWrath && HasAuthorizedRank(owner, BeastWithinLast))
        pet->CastSpell(pet, Bloodshed, true, nullptr, source->GetEffect(EFFECT_0));
    return true;
}

bool Activate(Player* player)
{
    if (!AscensionFreePick::Applies(player))
        return false;
    Pet* pet = player->GetPet();
    if (!pet || !pet->IsAlive() || pet->GetOwnerGUID() != player->GetGUID())
        return false;
    Aura* existing = pet->GetAura(PetWrath, player->GetGUID());
    bool const owned = !existing || existing->GetScriptValue(ActivatedKey);
    ActivationScope scope;
    player->CastSpell(pet, PetWrath, true);
    if (Aura* applied = pet->GetAura(PetWrath, player->GetGUID()))
    {
        if (owned)
            applied->SetScriptValue(ActivatedKey, 1);
        return true;
    }
    return false;
}

void Clear(Player* player)
{
    if (!player)
        return;
    if (Pet* pet = player->GetPet())
        if (Aura* aura = pet->GetAura(PetWrath, player->GetGUID()); aura && aura->GetScriptValue(ActivatedKey))
            pet->RemoveAurasDueToSpell(PetWrath, player->GetGUID());
    if (Aura* granted = player->GetAura(OwnerWrath, player->GetGUID()); granted &&
        granted->GetScriptValue(ParentKey) == PetWrath && granted->GetScriptValue(SourceKey))
        player->RemoveAurasDueToSpell(OwnerWrath, player->GetGUID());
}

bool IsOwnedArea52Pet(Unit const* pet)
{
    Unit* owner = pet ? pet->GetOwner() : nullptr;
    Player* player = owner ? owner->ToPlayer() : nullptr;
    return AscensionFreePick::Applies(player) && player->GetPet() == pet &&
        pet->GetOwnerGUID() == player->GetGUID();
}

float SpecialDamageMultiplier(Unit const* pet, SpellInfo const* spell)
{
    if (!spell || !IsOwnedArea52Pet(pet) || !pet->HasAura(PetWrath, pet->GetOwnerGUID()))
        return 1.0f;
    SpellInfo const* modifier = sSpellMgr->GetSpellInfo(SpecialAttackModifier);
    if (!modifier || !spell->IsAffected(modifier->SpellFamilyName, modifier->Effects[EFFECT_2].SpellClassMask))
        return 1.0f;
    Player* owner = pet->GetOwner()->ToPlayer();
    if (owner->HasAura(SpecialAttackModifier))
        return 1.0f;
    return 1.0f + float(modifier->Effects[EFFECT_2].CalcValue(owner)) / 100.0f;
}

bool BloodshedAffectsSpell(AuraEffect const* effect, SpellInfo const* spell)
{
    Unit* pet = effect ? effect->GetCaster() : nullptr;
    return effect && effect->GetId() == Bloodshed && spell && IsOwnedArea52Pet(pet) &&
        (!effect->GetMiscValue() || (effect->GetMiscValue() & spell->GetSchoolMask()));
}

float BloodshedSwingMultiplier(Unit const* target, Unit const* pet, SpellInfo const* spell)
{
    if (spell || !target || !IsOwnedArea52Pet(pet))
        return 1.0f;
    AuraEffect const* effect = target->GetAuraEffect(Bloodshed, EFFECT_1, pet->GetGUID());
    if (!effect || !(effect->GetMiscValue() & SPELL_SCHOOL_MASK_NORMAL))
        return 1.0f;
    return 1.0f + float(effect->GetAmount()) / 100.0f;
}
}
