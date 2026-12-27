#include "Area52Thunderpaw.h"
#include "Pet.h"
#include "Item.h"
#include "DBCStores.h"

namespace Area52Thunderpaw
{
constexpr uint32 Thunderstruck = 979727;
constexpr uint32 Pound = 997121;

bool ForkedLightning(Spell const* spell)
{
    Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    return AscensionFreePick::Applies(player) && player->IsInWorld() &&
        AscensionMysticEnchant::CollectionLoaded(player) &&
        player->HasAura(81111, player->GetGUID()) && AscensionMysticEnchant::GrantsActive(player, 81111) &&
        !player->HasAura(81091, player->GetGUID()) &&
        player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 421);
}

bool SelectForkedTargets(Spell* spell, std::list<WorldObject*>& targets,
    std::list<WorldObject*>& candidates, WorldObject* source, uint32 jumps, float radius)
{
    if (!source || !ForkedLightning(spell))
        return false;
    auto& depths = spell->area52ForkedLightningDepths;
    depths.clear();
    depths.emplace(source->GetGUID(), 0);
    std::vector<WorldObject*> parents{source};
    for (uint32 depth = 1; depth <= jumps && !parents.empty(); ++depth)
    {
        std::vector<WorldObject*> children;
        for (WorldObject* parent : parents)
        {
            uint32 const forks = urand(2, 4);
            for (uint32 fork = 0; fork < forks; ++fork)
            {
                auto closest = candidates.end();
                for (auto candidate = candidates.begin(); candidate != candidates.end(); ++candidate)
                    if (!depths.contains((*candidate)->GetGUID()) &&
                        parent->IsWithinDist(*candidate, radius) &&
                        parent->IsWithinLOSInMap(*candidate, VMAP::ModelIgnoreFlags::M2) &&
                        (closest == candidates.end() || parent->GetDistanceOrder(*candidate, *closest)))
                        closest = candidate;
                if (closest == candidates.end())
                    break;
                WorldObject* child = *closest;
                depths.emplace(child->GetGUID(), depth);
                targets.push_back(child);
                children.push_back(child);
                candidates.erase(closest);
            }
        }
        parents = std::move(children);
    }
    return true;
}

float ForkedMultiplier(Spell const* spell, ObjectGuid target, float sequential, float step)
{
    auto const found = spell->area52ForkedLightningDepths.find(target);
    if (found == spell->area52ForkedLightningDepths.end())
        return sequential;
    float multiplier = 1.0f;
    for (uint32 depth = 0; depth < found->second; ++depth)
        multiplier *= step;
    return multiplier;
}

bool AuthorizedVoltaicBite(Player const* player, SpellInfo const* info)
{
    if (sSpellMgr->GetFirstSpellInChain(info->Id) != 92830)
        return false;
    for (SpellInfo const* rank = sSpellMgr->GetSpellInfo(92826); rank; rank = rank->GetNextRankSpell())
        if (player->HasActiveSpell(rank->Id))
            for (SpellEffectInfo const& effect : rank->GetEffects())
                if (effect.TriggerSpell == info->Id)
                    return true;
    return false;
}

void SpendVolatileDischarge(Player* player, Unit* target, SpellInfo const* info)
{
    if (!AuthorizedVoltaicBite(player, info))
        return;
    Aura* stacks = player->GetAura(92832, player->GetGUID());
    if (!stacks || stacks->GetStackAmount() <= 3)
        return;
    SpellInfo const* chain = nullptr;
    for (SpellInfo const* rank = sSpellMgr->GetSpellInfo(421); rank; rank = rank->GetNextRankSpell())
        if (player->HasActiveSpell(rank->Id))
            chain = rank;
    if (!chain)
        return;
    uint32 const count = stacks->GetStackAmount();
    stacks->Remove();
    SpellCastTargets targets;
    targets.SetUnitTarget(target);
    CustomSpellValues values;
    values.AddSpellMod(SPELLVALUE_AREA52_VOLATILE_DISCHARGE_SNAPSHOT, count);
    if (player->CastSpell(targets, chain, &values, TRIGGERED_FULL_MASK) == SPELL_CAST_OK)
    {
        if (Aura* hide = player->GetAuraOfRankedSpell(92815, player->GetGUID()))
            hide->SetCharges(uint8(std::min<uint32>(255, hide->GetCharges() + count)));
    }
    else
        player->CastCustomSpell(92832, SPELLVALUE_AURA_STACK, count, player, true);
}

float NonManaCostCorrection(Unit const* caster, SpellInfo const* info)
{
    if (!info || info->PowerType == POWER_MANA ||
        !AscensionFreePick::Applies(caster ? caster->ToPlayer() : nullptr))
        return 0.0f;
    AuraEffect const* mastery = caster->GetAuraEffectOfRankedSpellOrTwin(31584, EFFECT_2);
    if (!mastery || mastery->GetAuraType() != SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT ||
        !(uint32(mastery->GetMiscValue()) & info->GetSchoolMask()))
        return 0.0f;
    return -float(mastery->GetAmount()) / 100.0f;
}

float DischargeMultiplier(Spell const* spell)
{
    if (!spell || !spell->GetScriptValue(92832))
        return 1.0f;
    Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player) ||
        !player->HasAura(997129, player->GetGUID()) || !AscensionMysticEnchant::GrantsActive(player, 997129) ||
        !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 421))
        return 1.0f;
    uint32 count = std::min<uint64>(6, spell->GetScriptValue(92832));
    return 1.0f + count * 0.1f;
}

void GenerateVolatileDischarge(Unit* attacker, Unit* target, SpellInfo const* info, uint32 damage)
{
    Player* player = attacker ? attacker->ToPlayer() : nullptr;
    if (!target || !info || !damage || target == attacker || !AscensionFreePick::Applies(player) ||
        !player->IsInWorld() || !AscensionMysticEnchant::CollectionLoaded(player) ||
        (player->GetShapeshiftForm() != FORM_BEAR && player->GetShapeshiftForm() != FORM_DIREBEAR) ||
        !player->HasAura(997129, player->GetGUID()) || !AscensionMysticEnchant::GrantsActive(player, 997129))
        return;
    SpendVolatileDischarge(player, target, info);
    player->CastSpell(player, 92832, true);
}

uint32 EmpoweredRank(Player const* player)
{
    if (!AscensionFreePick::Applies(player) || !player->IsInWorld())
        return 0;
    AuraEffect const* talent = player->GetAuraEffectOfRankedSpellOrTwin(30798, EFFECT_0);
    if (!talent || !player->HasActiveSpell(talent->GetId()))
        return 0;
    uint32 const rank = talent->GetSpellInfo()->GetRank();
    return rank <= 2 ? rank : 0;
}

uint32 EmpoweredElement(Item const* weapon)
{
    if (!weapon || weapon->IsBroken())
        return 0;
    auto const* enchant = sSpellItemEnchantmentStore.LookupEntry(weapon->GetEnchantmentId(TEMP_ENCHANTMENT_SLOT));
    if (!enchant)
        return 0;
    for (uint8 slot = 0; slot < MAX_ITEM_ENCHANTMENT_EFFECTS; ++slot)
    {
        if (enchant->type[slot] != ITEM_ENCHANTMENT_TYPE_EQUIP_SPELL)
            continue;
        SpellInfo const* imbue = sSpellMgr->GetSpellInfo(enchant->spellid[slot]);
        if (!imbue || imbue->SpellFamilyName != SPELLFAMILY_SHAMAN)
            continue;
        if (imbue->SpellFamilyFlags[0] & 0x200000)
            return 987622;
        if (imbue->SpellFamilyFlags[2] & 0x400000)
            return 987623;
    }
    return 0;
}

void EmpoweredHit(Unit* attacker, Unit* target, SpellInfo const* info, uint32 damage)
{
    Player* player = attacker ? attacker->ToPlayer() : nullptr;
    uint32 const rank = EmpoweredRank(player);
    if (!rank || !target || target == attacker || !info || !damage)
        return;
    bool const bite = AuthorizedVoltaicBite(player, info);
    uint32 const root = sSpellMgr->GetFirstSpellInChain(info->Id);
    if (!bite && ((root != 32175 && root != 32176) || !player->HasActiveSpell(17364)))
        return;
    for (WeaponAttackType hand : {BASE_ATTACK, OFF_ATTACK})
    {
        if (hand != (root == 32176 ? OFF_ATTACK : BASE_ATTACK) || !player->CanUseAttackType(hand))
            continue;
        uint32 const element = EmpoweredElement(player->GetWeaponForAttack(hand, false));
        SpellInfo const* bonus = element ? sSpellMgr->GetSpellInfo(element) : nullptr;
        if (!bonus || (rank == 1 && !roll_chance_i(50)))
            continue;
        SpellCastTargets targets;
        targets.SetUnitTarget(target);
        CustomSpellValues values;
        values.AddSpellMod(SPELLVALUE_MELEE_ATTACK_TYPE, hand);
        player->CastSpell(targets, bonus, &values, TRIGGERED_FULL_MASK);
    }
}

void EmpoweredAfterCast(Spell* spell)
{
    Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    uint32 const rank = EmpoweredRank(player);
    if (!rank || !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 17364))
        return;
    if (rank == 2 || roll_chance_i(50))
        player->CastSpell(player, 965986, true);
}

uint32 PetDamage(Unit* attacker, uint32 damage)
{
    Pet* pet = attacker ? attacker->ToPet() : nullptr;
    Player* owner = pet ? pet->GetOwner() : nullptr;
    if (!AscensionFreePick::Applies(owner) || damage <= 0 || pet->getPetType() != HUNTER_PET ||
        pet->GetCreatureType() != CREATURE_TYPE_BEAST || owner->GetPet() != pet)
        return damage;
    AuraEffect const* talent = owner->GetAuraEffectOfRankedSpellOrTwin(56339, EFFECT_0);
    if (!talent || !owner->HasActiveSpell(talent->GetId()))
        return damage;
    uint32 const rank = talent->GetSpellInfo()->GetRank();
    if (rank < 1 || rank > 3)
        return damage;
    if (SpellInfo const* helper = sSpellMgr->GetSpellInfo(965729 + rank))
        AddPct(damage, std::max(0, helper->Effects[EFFECT_1].CalcValue(owner)));
    return damage;
}

class Damage final : public UnitScript
{
public:
    Damage() : UnitScript("area52_thunderpaw_damage", true,
        {UNITHOOK_MODIFY_SPELL_DAMAGE_TAKEN, UNITHOOK_MODIFY_MELEE_DAMAGE})
    {
    }

    void ModifySpellDamageTaken(Unit* target, Unit* attacker, int32& damage, SpellInfo const* info) override
    {
        if (!target || !info || damage <= 0)
            return;
        damage = PetDamage(attacker, damage);
        Player* player = attacker ? attacker->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player))
            return;
        if (player->MatchesSpellInteraction(info->Id, 6343))
            if (Aura const* enchant = player->GetAura(Thunderstruck, player->GetGUID()))
                damage += int32(CalculatePct(std::max(0, player->SpellBaseDamageBonusDone(info->GetSchoolMask())),
                    (target->IsControlledByPlayer() ? 3 : 5) * enchant->GetStackAmount()));
        if ((player->GetShapeshiftForm() == FORM_BEAR || player->GetShapeshiftForm() == FORM_DIREBEAR) &&
            player->HasAura(Pound, player->GetGUID()) && player->MatchesSpellInteraction(info->Id, 20243))
            if (Aura const* lacerate = target->GetAuraOfRankedSpellOrTwin(33745, player->GetGUID()))
                AddPct(damage, 5 * std::min<uint32>(5, lacerate->GetStackAmount()));
    }

    void ModifyMeleeDamage(Unit* target, Unit* attacker, uint32& damage) override
    {
        if (target)
            damage = PetDamage(attacker, damage);
    }
};

class TalentLifecycle final : public UnitScript
{
public:
    TalentLifecycle() : UnitScript("area52_thunderpaw_talent_lifecycle", true, {UNITHOOK_ON_AURA_REMOVE})
    {
    }

    void OnAuraRemove(Unit* unit, AuraApplication* application, AuraRemoveMode) override
    {
        Player* player = unit ? unit->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !application ||
            application->GetBase()->GetCasterGUID() != player->GetGUID())
            return;
        uint32 const id = application->GetBase()->GetId();
        if (id == 30798 || id == 830798)
            player->RemoveAurasDueToSpell(965986, player->GetGUID());
    }
};

bool Supported(uint32 spell)
{
    if (spell == 997129)
    {
        SpellInfo const* enchant = sSpellMgr->GetSpellInfo(spell);
        SpellInfo const* discharge = sSpellMgr->GetSpellInfo(92832);
        if (!enchant || !discharge || discharge->StackAmount != 6)
            return false;
        constexpr std::array<uint32, 3> originals{6343, 324, 17364};
        constexpr std::array<uint32, 3> replacements{92806, 92815, 92826};
        for (uint32 slot = 0; slot < originals.size(); ++slot)
        {
            auto const& effect = enchant->Effects[slot];
            if (!sSpellMgr->GetSpellInfo(originals[slot]) ||
                effect.ApplyAuraName != SPELL_AURA_ASCENSION_OVERRIDE_SPELL ||
                effect.MiscValue != int32(originals[slot]) || effect.BasePoints != int32(replacements[slot]))
                return false;
        }
        for (uint32 id : {421u, 987620u, 987621u, 92826u, 92830u})
            if (!sSpellMgr->GetSpellInfo(id))
                return false;
        for (uint32 id = 92806; id <= 92825; ++id)
            if (!sSpellMgr->GetSpellInfo(id))
                return false;
        for (uint32 id = 93689; id <= 93702; ++id)
            if (!sSpellMgr->GetSpellInfo(id))
                return false;
        return true;
    }

    if (spell == 81111)
        return sSpellMgr->GetSpellInfo(81111) && sSpellMgr->GetSpellInfo(421);
    if (spell == Thunderstruck)
        return sSpellMgr->GetSpellInfo(Thunderstruck) && sSpellMgr->GetSpellInfo(6343);
    if (spell == Pound)
    {
        SpellInfo const* info = sSpellMgr->GetSpellInfo(Pound);
        return info && info->Effects[EFFECT_0].ApplyAuraName == SPELL_AURA_ASCENSION_OVERRIDE_SPELL &&
            info->Effects[EFFECT_0].BasePoints == 997476 && !info->Effects[EFFECT_0].DieSides &&
            info->Effects[EFFECT_0].MiscValue == 20243 && !info->Effects[EFFECT_0].MiscValueB &&
            !info->Effects[EFFECT_1].IsEffect() &&
            sSpellMgr->GetSpellInfo(997476) && sSpellMgr->GetSpellInfo(33745);
    }
    return false;
}
}

class aura_area52_thunderpaw_empowered_talent : public AuraScript
{
    PrepareAuraScript(aura_area52_thunderpaw_empowered_talent);

    bool Check(ProcEventInfo&)
    {
        return !AscensionFreePick::Applies(GetTarget()->ToPlayer());
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_thunderpaw_empowered_talent::Check);
    }
};

class aura_area52_thunderpaw_electrified : public AuraScript
{
    PrepareAuraScript(aura_area52_thunderpaw_electrified);

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({965987, 30798, 830798});
    }

    bool Check(ProcEventInfo& event)
    {
        Player* player = GetTarget()->ToPlayer();
        DamageInfo* hit = event.GetDamageInfo();
        Unit* victim = hit ? hit->GetVictim() : nullptr;
        return Area52Thunderpaw::EmpoweredRank(player) && GetCasterGUID() == player->GetGUID() &&
            event.GetActor() == player && victim && victim != player && hit->GetDamage() &&
            !event.GetSpellInfo() && !hit->GetSpellInfo() &&
            (event.GetTypeMask() & PROC_FLAG_DONE_MELEE_AUTO_ATTACK);
    }

    void Strike(AuraEffect const* effect, ProcEventInfo& event)
    {
        PreventDefaultAction();
        GetTarget()->CastSpell(event.GetDamageInfo()->GetVictim(), 965987, true, nullptr, effect);
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_thunderpaw_electrified::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_thunderpaw_electrified::Strike, EFFECT_1, SPELL_AURA_DUMMY);
    }
};
