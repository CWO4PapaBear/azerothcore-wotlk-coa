#include "Area52PetMystics.h"
#include "AscensionMysticEnchant.h"
#include "Pet.h"

namespace Area52PetMystics
{
namespace
{
constexpr uint32 Fury = 919616;
constexpr uint32 FuryHelper = 9901100;
constexpr uint32 HelperSource = 0xA520F401;
constexpr char StateKey[] = "area52.pet.mystics";

struct State : DataMap::Base
{
    ObjectGuid Pet;
    ObjectGuid Charm;
    uint32 Catlike = 0;
    uint32 Endurance = 0;
    uint32 Passives = 0;
    bool Beast = false;
};

bool TamedBeast(Player const* owner)
{
    Pet const* pet = owner ? owner->GetPet() : nullptr;
    return pet && pet->getPetType() == HUNTER_PET && pet->GetCreatureType() == CREATURE_TYPE_BEAST;
}

bool CompanionType(Unit const* actor)
{
    if (!actor || !actor->ToCreature())
        return false;
    switch (actor->GetCreatureType())
    {
        case CREATURE_TYPE_BEAST:
        case CREATURE_TYPE_DRAGONKIN:
        case CREATURE_TYPE_DEMON:
        case CREATURE_TYPE_ELEMENTAL:
        case CREATURE_TYPE_UNDEAD:
            return true;
        default:
            return false;
    }
}

Player* Controller(Unit const* actor)
{
    Unit* source = actor ? actor->GetCharmerOrOwner() : nullptr;
    Player* owner = source ? source->ToPlayer() : nullptr;
    if (!AscensionFreePick::Applies(owner) || !CompanionType(actor) || !actor->IsInWorld())
        return nullptr;
    if (actor->IsPet())
        return owner->GetGuardianPet() == actor && actor->GetOwnerGUID() == owner->GetGUID() ? owner : nullptr;
    if (owner->GetCharm() == actor && actor->GetCharmerGUID() == owner->GetGUID())
        return owner;
    return nullptr;
}

Aura* Source(Player* owner)
{
    if (!owner || !AscensionMysticEnchant::CollectionLoaded(owner) ||
        !AscensionMysticEnchant::CanRetainBuffSource(owner, Fury) ||
        !AscensionMysticEnchant::GrantsActive(owner, Fury))
        return nullptr;
    Aura* aura = owner->GetAura(Fury, owner->GetGUID());
    return aura && !aura->IsRemoved() ? aura : nullptr;
}

uint32 Copies(Player* owner, uint32 id)
{
    Aura* aura = owner ? owner->GetAura(id, owner->GetGUID()) : nullptr;
    return aura && !aura->IsRemoved() ? aura->GetStackAmount() : 0;
}

void RemoveHelper(Player* owner, Unit* target)
{
    if (!owner || !target)
        return;
    Aura* aura = target->GetAura(FuryHelper, owner->GetGUID());
    if (aura && aura->GetScriptValue(HelperSource))
        target->RemoveAurasDueToSpell(FuryHelper, owner->GetGUID());
}

void RemoveOld(Player* owner, ObjectGuid guid, Unit* pet, Unit* charm)
{
    if (!guid || (pet && pet->GetGUID() == guid) || (charm && charm->GetGUID() == guid))
        return;
    if (owner->IsInWorld() && owner->FindMap())
        RemoveHelper(owner, ObjectAccessor::GetUnit(*owner, guid));
}

bool NativeGeneral(Player* owner, Unit* target, AuraEffect const* effect)
{
    Aura* passive = target->GetAura(8875, target->GetGUID());
    AuraEffect const* native = passive ? passive->GetEffect(EFFECT_0) : nullptr;
    return passive && !passive->IsRemoved() && native &&
        native->GetAuraType() == SPELL_AURA_MOD_DAMAGE_PERCENT_DONE &&
        target->GetSpellModOwner() == owner && effect->GetSpellModifier() &&
        owner->IsAffectedBySpellmod(passive->GetSpellInfo(), effect->GetSpellModifier(), nullptr);
}

void SyncHelper(Player* owner, Unit* target)
{
    Aura* root = Source(owner);
    if (!target)
        return;
    if (!root || Controller(target) != owner || !target->IsAlive())
    {
        RemoveHelper(owner, target);
        return;
    }
    AuraEffect const* effect = root->GetEffect(EFFECT_0);
    int32 const amount = effect ? effect->GetAmount() : 0;
    if (amount <= 0 || !Ready())
    {
        RemoveHelper(owner, target);
        return;
    }
    if (NativeGeneral(owner, target, effect))
    {
        RemoveHelper(owner, target);
        return;
    }
    Aura* existing = target->GetAura(FuryHelper, owner->GetGUID());
    if (existing && !existing->GetScriptValue(HelperSource))
        return;
    if (existing && existing->GetScriptValue(HelperSource) == root->GetApplySequence() &&
        existing->GetEffect(EFFECT_0)->GetAmount() == amount)
        return;
    RemoveHelper(owner, target);
    owner->CastCustomSpell(FuryHelper, SPELLVALUE_BASE_POINT0, amount, target, true, nullptr, effect);
    if (Aura* aura = target->GetAura(FuryHelper, owner->GetGUID()))
        aura->SetScriptValue(HelperSource, root->GetApplySequence());
}
}

bool Ready()
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Fury);
    SpellInfo const* helper = sSpellMgr->GetSpellInfo(FuryHelper);
    return root && helper && root->Effects[EFFECT_0].ApplyAuraName == SPELL_AURA_ADD_FLAT_MODIFIER &&
        root->Effects[EFFECT_0].MiscValue == SPELLMOD_ALL_EFFECTS &&
        root->Effects[EFFECT_1].ApplyAuraName == SPELL_AURA_ADD_PCT_MODIFIER &&
        root->Effects[EFFECT_1].MiscValue == SPELLMOD_DAMAGE &&
        helper->Effects[EFFECT_0].Effect == SPELL_EFFECT_APPLY_AURA &&
        helper->Effects[EFFECT_0].ApplyAuraName == SPELL_AURA_MOD_DAMAGE_PERCENT_DONE &&
        helper->Effects[EFFECT_0].MiscValue == SPELL_SCHOOL_MASK_ALL && helper->IsPassive() &&
        !helper->Effects[EFFECT_1].IsEffect() && !helper->Effects[EFFECT_2].IsEffect() && !helper->ProcFlags;
}

bool Ready(std::uint32_t enchant)
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(enchant);
    if (!root)
        return false;
    if (enchant == Fury)
        return Ready() && sSpellMgr->GetSpellInfo(19577);
    if (enchant == 953262)
        return root->Effects[EFFECT_0].ApplyAuraName == SPELL_AURA_ADD_PCT_MODIFIER &&
            root->Effects[EFFECT_0].MiscValue == SPELLMOD_COOLDOWN &&
            sSpellMgr->GetSpellInfo(19574) && sSpellMgr->GetSpellInfo(19577);
    uint32 const passiveId = enchant == 934462 ? 34667 : enchant == 919585 ? 19581 : 0;
    SpellInfo const* passive = sSpellMgr->GetSpellInfo(passiveId);
    uint8 const index = enchant == 934462 ? EFFECT_1 : EFFECT_0;
    return passive && root->Effects[index].ApplyAuraName == SPELL_AURA_ADD_FLAT_MODIFIER &&
        root->Effects[index].MiscValue == SPELLMOD_ALL_EFFECTS &&
        passive->IsAffected(root->SpellFamilyName, root->Effects[index].SpellClassMask) &&
        passive->Effects[EFFECT_0].ApplyAuraName ==
            (enchant == 934462 ? SPELL_AURA_MOD_DODGE_PERCENT : SPELL_AURA_MOD_INCREASE_HEALTH_PERCENT);
}

bool RejectNarrowModifier(Player const* owner, SpellInfo const* spell, SpellModifier const* modifier,
    Unit const* castActor)
{
    if (!owner || !spell || !modifier || !AscensionFreePick::Applies(owner))
        return false;
    if (modifier->spellId == 53257 && modifier->op == SPELLMOD_CRITICAL_CHANCE)
        return !TamedBeast(owner) || !castActor || castActor != owner->GetPet();
    if (TamedBeast(owner))
        return false;
    if ((modifier->spellId == 934462 || modifier->spellId == 919585) &&
        modifier->op == SPELLMOD_ALL_EFFECTS)
        return true;
    return modifier->spellId == 953262 && modifier->op == SPELLMOD_COOLDOWN &&
        spell->IsAffected(SPELLFAMILY_HUNTER, flag96(0, 0x10000000, 0));
}

float SpecialMultiplier(Unit const* actor, SpellInfo const* spell, bool periodic)
{
    Player* owner = Controller(actor);
    Aura* root = Source(owner);
    if (!root || !spell || periodic || spell->IsAutoRepeatRangedSpell())
        return 1.0f;
    AuraEffect const* effect = root->GetEffect(EFFECT_1);
    if (!effect || !spell->ValidateAttribute6SpellDamageMods(actor, effect, periodic))
        return 1.0f;
    if (actor->GetSpellModOwner() == owner && effect->GetSpellModifier() &&
        owner->IsAffectedBySpellmod(spell, effect->GetSpellModifier(), nullptr))
        return 1.0f;
    return 1.0f + float(effect->GetAmount()) / 100.0f;
}

void Synchronize(Player* owner)
{
    if (!owner || !owner->IsInWorld() || !owner->FindMap())
        return;
    if (!AscensionFreePick::Applies(owner))
    {
        Clear(owner);
        return;
    }
    auto* state = owner->CustomData.GetDefault<State>(StateKey);
    Unit* pet = owner->GetPet();
    Unit* charm = owner->GetCharm();
    RemoveOld(owner, state->Pet, pet, charm);
    RemoveOld(owner, state->Charm, pet, charm);
    uint32 const catlike = Copies(owner, 934462);
    uint32 const endurance = Copies(owner, 919585);
    uint32 const passives = pet ? uint32(pet->HasAura(19581)) + 2 * uint32(pet->HasAura(34667)) +
        4 * uint32(pet->HasAura(8875)) : 0;
    bool const beast = TamedBeast(owner);
    ObjectGuid const petGuid = pet ? pet->GetGUID() : ObjectGuid::Empty;
    if (pet && (state->Pet != petGuid || state->Catlike != catlike || state->Endurance != endurance ||
        state->Passives != passives || state->Beast != beast))
        for (uint32 id : {19581u, 34667u, 8875u})
            if (Aura* aura = pet->GetAura(id, pet->GetGUID()))
                for (uint8 slot = 0; slot < MAX_SPELL_EFFECTS; ++slot)
                    if (AuraEffect* effect = aura->GetEffect(slot))
                        effect->RecalculateAmount();
    SyncHelper(owner, pet);
    if (charm != pet)
        SyncHelper(owner, charm);
    state->Pet = petGuid;
    state->Charm = charm ? charm->GetGUID() : ObjectGuid::Empty;
    state->Catlike = catlike;
    state->Endurance = endurance;
    state->Passives = passives;
    state->Beast = beast;
}

void Clear(Player* owner)
{
    if (!owner)
        return;
    auto* state = owner->CustomData.Get<State>(StateKey);
    RemoveHelper(owner, owner->GetPet());
    RemoveHelper(owner, owner->GetCharm());
    if (state)
    {
        RemoveOld(owner, state->Pet, owner->GetPet(), owner->GetCharm());
        RemoveOld(owner, state->Charm, owner->GetPet(), owner->GetCharm());
        *state = {};
    }
}

void Release(Player* owner, Unit* companion)
{
    RemoveHelper(owner, companion);
}
}
