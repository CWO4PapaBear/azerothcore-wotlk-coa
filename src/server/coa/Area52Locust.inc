#include "Area52LocustRules.h"

namespace Area52Locust
{
bool Active(Player* player, uint32 enchant)
{
    return player && AscensionFreePick::Applies(player) && player->HasAura(enchant) &&
        AscensionMysticEnchant::GrantsActive(player, enchant);
}

bool Matches(Player* player, SpellInfo const* info, uint32 original)
{
    return player && info && player->MatchesSpellInteraction(info->Id, original);
}

Aura* OwnedPeriodic(Player* player, Unit* target, uint32 original)
{
    if (!player || !target)
        return nullptr;
    for (AuraEffect* effect : target->GetAuraEffectsByType(SPELL_AURA_PERIODIC_DAMAGE))
        if (effect->GetCasterGUID() == player->GetGUID() &&
            player->MatchesSpellInteraction(effect->GetId(), original))
            return effect->GetBase();
    return nullptr;
}

bool ShotOrSting(Player* player, SpellInfo const* info)
{
    for (uint32 root : {75u, 3044u, 2643u, 1978u, 3034u, 3043u, 53301u, 53351u, 19434u, 34490u, 19503u, 19801u, Steady, Chimera})
        if (Matches(player, info, root))
            return true;
    return false;
}

// Restore the client mapping before SendInitialSpells deduplicates shared ranks.
void RestoreShotMapping(Player* player)
{
    if (player->IsInWorld() || !player->HasSpell(Steady))
        return;
    for (auto it = LocustRanks.rbegin(); it != LocustRanks.rend(); ++it)
        if (player->HasActiveSpell(*it))
        {
            for (uint32 rank : {Steady, 34120u, 49051u, 49052u})
                player->SetTemporarySpellReplacement(rank, *it);
            break;
        }
}

void Synchronize(Player* player)
{
    if (!player || !AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player))
        return;
    if (player->GetTemporarySpellReplacement(3034) == ToxicSurge)
        player->SetTemporarySpellReplacement(3034, 0);
    if (!Active(player, Locust) &&
        !AscensionMysticEnchant::HasIndependentGrant(player, ToxicAmmo, Locust))
        player->RemoveAurasDueToSpell(ToxicAmmo, player->GetGUID());
    uint32 replacement = 0;
    if (Active(player, Locust) && player->HasSpell(Steady))
        for (uint32 rank : LocustRanks)
            if (player->HasSpell(rank))
                replacement = rank;
    for (uint32 rank : {Steady, 34120u, 49051u, 49052u})
    {
        uint32 const current = player->GetTemporarySpellReplacement(rank);
        bool const ours = std::find(LocustRanks.begin(), LocustRanks.end(), current) != LocustRanks.end();
        if (replacement || ours)
            player->SetTemporarySpellReplacement(rank, replacement);
    }
    if (!Active(player, WildWrath) &&
        !AscensionMysticEnchant::HasIndependentGrant(player, WrathBuff, WildWrath))
        player->RemoveAurasDueToSpell(WrathBuff, player->GetGUID());
}

void BombReduction(Player* player, uint32 points)
{
    if (!Active(player, PoisonBomb) || !points || !roll_chance_i(std::min(points, 5u) * 20))
        return;
    player->CastSpell(player, BombCooldown, true);
}
}

bool Area52ToxicAmmoApplies(Player* player, Spell* spell, Unit const* victim)
{
    Unit const* target = victim ? victim : spell ? spell->m_targets.GetUnitTarget() : nullptr;
    return Area52Locust::Active(player, Area52Locust::Locust) && target && player->GetDistance(target) > 5.0f;
}

class area52_locust_casts : public AllSpellScript
{
public:
    area52_locust_casts() : AllSpellScript("area52_locust_casts",
        {ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_HIT_RESULT, ALLSPELLHOOK_ON_CALCULATED_TARGET}) { }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52Locust;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (player && spell && Active(player, Locust) && Matches(player, info, InstantPoison) &&
            spell->m_CastItem && spell->m_CastItem == player->GetWeaponForAttack(RANGED_ATTACK, true))
            spell->SetScriptValue(ToxicAmmo, 1);
        if (player && spell && !spell->IsTriggered() && Active(player, WildWrath) && Matches(player, info, Wrath))
            if (Aura* buff = player->GetAura(WrathBuff, player->GetGUID()))
                spell->SetScriptValue(WrathBuff, buff->GetStackAmount());
        if (!player || !spell || spell->IsTriggered() || spell->GetScriptValue(PoisonBomb))
            return;
        if (Matches(player, info, Eviscerate) || Matches(player, info, Envenom))
        {
            spell->SetScriptValue(PoisonBomb, 1);
            BombReduction(player, player->GetComboPoints());
        }
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo&) override
    {
        using namespace Area52Locust;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        uint32 const stacks = spell ? spell->GetScriptValue(WrathBuff) : 0;
        if (!player || !stacks || target != spell->m_targets.GetUnitTarget() ||
            spell->GetScriptValue(WrathMana) || !Active(player, WildWrath))
            return;
        spell->SetScriptValue(WrathMana, 1);
        if (Aura* buff = player->GetAura(WrathBuff, player->GetGUID()))
            buff->ModStackAmount(-int32(std::min<uint32>(stacks, buff->GetStackAmount())));
        player->CastSpell(player, WrathMana, true);
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        using namespace Area52Locust;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (player && target && miss == SPELL_MISS_NONE && target == spell->m_targets.GetUnitTarget())
        {
            SpellInfo const* info = spell->GetSpellInfo();
            if (Active(player, Locust))
            {
                if (!spell->IsTriggered() && info->Id != ToxicSurge && Matches(player, info, 3034) &&
                    !spell->GetScriptValue(ToxicSurge) && OwnedPeriodic(player, target, DeadlyPoison))
                {
                    spell->SetScriptValue(ToxicSurge, 1);
                    player->CastSpell(target, ToxicSurge, true);
                }
                if (!spell->IsTriggered() && !spell->GetScriptValue(ToxicAmmo) &&
                    (Matches(player, info, 3043) || Matches(player, info, 3045)))
                {
                    spell->SetScriptValue(ToxicAmmo, 1);
                    player->CastSpell(player, ToxicAmmo, true);
                }
                else if (spell->GetScriptValue(ToxicAmmo) == 1 && Matches(player, info, InstantPoison) &&
                    player->GetAura(ToxicAmmo, player->GetGUID()) && player->GetDistance(target) > 5.0f)
                {
                    spell->SetScriptValue(ToxicAmmo, 2);
                    player->CastSpell(target, DeadlyPoison, true);
                }
            }
            if (Active(player, WildWrath) && !spell->IsTriggered() && !spell->GetScriptValue(WildWrath) &&
                ShotOrSting(player, info))
            {
                spell->SetScriptValue(WildWrath, 1);
                bool const guaranteed = Matches(player, info, Steady) || Matches(player, info, Chimera);
                SpellInfo const* chance = sSpellMgr->GetSpellInfo(guaranteed ? WildWrath : 984928);
                if (chance && roll_chance_i(chance->ProcChance))
                    player->CastSpell(player, WrathBuff, true);
            }
            if (Active(player, WildWrath) && spell->GetScriptValue(WrathBuff) >= 3 &&
                !spell->GetScriptValue(WrathRefresh) && Matches(player, info, Wrath))
            {
                spell->SetScriptValue(WrathRefresh, 1);
                if (Aura* swarm = OwnedPeriodic(player, target, InsectSwarm))
                    swarm->RefreshDuration();
                player->CastSpell(player, WrathRefresh, true);
            }
            if (Active(player, Locust) && damage)
            {
                if (!spell->GetScriptValue(LocustCooldown) &&
                    (Matches(player, info, LocustShot) || info->Id == ToxicSurge) &&
                    OwnedPeriodic(player, target, SerpentSting))
                {
                    spell->SetScriptValue(LocustCooldown, 1);
                    player->CastSpell(player, LocustCooldown, true);
                }
                if (info->Id == WildQuiver && OwnedPeriodic(player, target, InsectSwarm) &&
                    !spell->GetScriptValue(LocustSwarm))
                {
                    spell->SetScriptValue(LocustSwarm, 1);
                    player->CastSpell(target->GetPositionX(), target->GetPositionY(), target->GetPositionZ(),
                        LocustSwarm, true);
                }
                if ((Matches(player, info, Chimera) || info->Id == ToxicSurge) &&
                    !spell->GetScriptValue(WildQuiver))
                {
                    spell->SetScriptValue(WildQuiver, 1);
                    for (uint32 rank : {53217u, 53216u, 53215u})
                        if (Aura* quiver = player->GetAura(rank, player->GetGUID()))
                        {
                            if (roll_chance_i(quiver->GetSpellInfo()->ProcChance))
                                player->CastSpell(target, WildQuiver, true);
                            break;
                        }
                }
            }
        }
        if (!Active(player, Expunge) || spell->IsTriggered() || !target || !target->IsAlive() ||
            miss != SPELL_MISS_NONE || !damage || spell->GetScriptValue(Expunge) ||
            target != spell->m_targets.GetUnitTarget())
            return;
        if (Matches(player, spell->GetSpellInfo(), Chimera) || Matches(player, spell->GetSpellInfo(), Mongoose))
        {
            spell->SetScriptValue(Expunge, 1);
            player->CastSpell(target, CobraVenom, true);
        }
    }

};

class area52_locust_metadata : public GlobalScript
{
public:
    area52_locust_metadata() : GlobalScript("area52_locust_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        using namespace Area52Locust;
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (std::find(LocustRanks.begin(), LocustRanks.end(), info->Id) != LocustRanks.end())
            info->Effects[EFFECT_0].Effect = 0;
        if (info->Id == ToxicSurge)
            if (SpellInfo const* viper = sSpellMgr->GetSpellInfo(3034))
            {
                info->CategoryEntry = viper->CategoryEntry;
                info->Attributes = viper->Attributes;
                info->AttributesEx = viper->AttributesEx;
                info->AttributesEx2 = viper->AttributesEx2;
                info->AttributesEx3 = viper->AttributesEx3;
                info->AttributesEx4 = viper->AttributesEx4;
                info->AttributesEx5 = viper->AttributesEx5;
                info->AttributesEx6 = viper->AttributesEx6;
                info->AttributesEx7 = viper->AttributesEx7;
                info->Stances = viper->Stances;
                info->StancesNot = viper->StancesNot;
                info->FacingCasterFlags = viper->FacingCasterFlags;
                info->CastTimeEntry = viper->CastTimeEntry;
                info->RecoveryTime = viper->RecoveryTime;
                info->CategoryRecoveryTime = viper->CategoryRecoveryTime;
                info->StartRecoveryCategory = viper->StartRecoveryCategory;
                info->StartRecoveryTime = viper->StartRecoveryTime;
                info->InterruptFlags = viper->InterruptFlags;
                info->PowerType = viper->PowerType;
                info->ManaCost = viper->ManaCost;
                info->ManaCostPerlevel = viper->ManaCostPerlevel;
                info->ManaPerSecond = viper->ManaPerSecond;
                info->ManaPerSecondPerLevel = viper->ManaPerSecondPerLevel;
                info->ManaCostPercentage = viper->ManaCostPercentage;
                info->RangeEntry = viper->RangeEntry;
                info->Speed = viper->Speed;
                info->EquippedItemClass = viper->EquippedItemClass;
                info->EquippedItemSubClassMask = viper->EquippedItemSubClassMask;
                info->EquippedItemInventoryTypeMask = viper->EquippedItemInventoryTypeMask;
                info->DmgClass = viper->DmgClass;
                info->PreventionType = viper->PreventionType;
                info->Effects[EFFECT_0].BonusMultiplier = 0.0f;
            }
        if (info->Id == ToxicAmmo)
            info->RangeEntry = sSpellRangeStore.LookupEntry(1);
        if (info->Id == ToxicAmmo || info->Id == 984672)
        {
            info->ProcFlags = 0;
            for (SpellEffIndex index : {EFFECT_0, EFFECT_1})
            {
                info->Effects[index].ApplyAuraName = SPELL_AURA_DUMMY;
                info->Effects[index].TriggerSpell = 0;
            }
        }
        if (info->Id == WildWrath)
        {
            info->ProcFlags = 0;
            for (SpellEffIndex index : {EFFECT_0, EFFECT_1})
            {
                info->Effects[index].ApplyAuraName = SPELL_AURA_DUMMY;
                info->Effects[index].TriggerSpell = 0;
            }
        }
        if (info->Id == WrathBuff)
        {
            info->ProcFlags = 0;
            info->Effects[EFFECT_2].ApplyAuraName = SPELL_AURA_ADD_FLAT_MODIFIER;
            info->Effects[EFFECT_2].MiscValue = SPELLMOD_CRITICAL_CHANCE;
            info->Effects[EFFECT_2].BasePoints = info->Effects[EFFECT_1].BasePoints;
            info->Effects[EFFECT_2].DieSides = info->Effects[EFFECT_1].DieSides;
            info->Effects[EFFECT_2].SpellClassMask = info->Effects[EFFECT_1].SpellClassMask;
            info->Effects[EFFECT_2].TriggerSpell = 0;
        }
        if (info->Id == WrathRefresh)
        {
            info->Effects[EFFECT_0].Effect = 0;
            info->Effects[EFFECT_1].Effect = 0;
            info->Effects[EFFECT_2].BasePoints = -1;
            info->Effects[EFFECT_2].DieSides = 1;
        }
        if (info->Id == Expunge)
            info->ProcFlags = 0;
        if (info->Id == PoisonBomb)
        {
            info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_1].TriggerSpell = 0;
        }
        if (info->Id == BombCooldown)
        {
            info->Effects[EFFECT_0].BasePoints = -4001;
            info->Effects[EFFECT_0].DieSides = 1;
        }
    }
};

class spell_area52_poison_bomb : public SpellScript
{
    PrepareSpellScript(spell_area52_poison_bomb);

    bool Load() override
    {
        return Area52Locust::Active(GetOriginalCaster() ? GetOriginalCaster()->ToPlayer() : nullptr,
            Area52Locust::PoisonBomb);
    }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({2818}); }

    void Apply(SpellEffIndex)
    {
        Unit* caster = GetOriginalCaster();
        Unit* target = GetHitUnit();
        if (!target || !target->IsAlive() || !caster ||
            !Area52Locust::Active(caster->ToPlayer(), Area52Locust::PoisonBomb))
            return;
        uint32 const count = GetSpellInfo()->Id == Area52Locust::Bomb ? 2 : 1;
        for (uint32 i = 0; i < count; ++i)
            caster->CastSpell(target, 2818, true);
    }

    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_area52_poison_bomb::Apply, EFFECT_0, SPELL_EFFECT_DUMMY);
    }
};

class aura_area52_poison_bomb : public AuraScript
{
    PrepareAuraScript(aura_area52_poison_bomb);

    bool Load() override
    {
        return Area52Locust::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr,
            Area52Locust::PoisonBomb);
    }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({Area52Locust::BombPulse}); }

    void Tick(AuraEffect const* effect)
    {
        PreventDefaultAction();
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (Area52Locust::Active(player, Area52Locust::PoisonBomb) && GetTarget()->IsAlive())
            player->CastSpell(GetTarget(), Area52Locust::BombPulse, true, nullptr, effect);
    }

    void Register() override
    {
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_area52_poison_bomb::Tick,
            EFFECT_1, SPELL_AURA_PERIODIC_TRIGGER_SPELL);
    }
};

class aura_area52_cobra_venom : public AuraScript
{
    PrepareAuraScript(aura_area52_cobra_venom);

    bool Load() override
    {
        return Area52Locust::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr,
            Area52Locust::Expunge);
    }

    bool _expunged = false;

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({Area52Locust::VenomBurst}); }

    void Burst()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (_expunged || !Area52Locust::Active(player, Area52Locust::Expunge))
            return;
        _expunged = true;
        Unit* target = GetTarget();
        player->CastSpell(target->GetPositionX(), target->GetPositionY(), target->GetPositionZ(),
            Area52Locust::VenomBurst, true);
    }

    void Apply(AuraEffect const*, AuraEffectHandleModes)
    {
        if (GetStackAmount() >= GetSpellInfo()->StackAmount)
        {
            Burst();
            Remove();
        }
    }

    void Removed(AuraEffect const*, AuraEffectHandleModes)
    {
        if (GetTargetApplication()->GetRemoveMode() == AURA_REMOVE_BY_DEATH)
            Burst();
    }

    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(aura_area52_cobra_venom::Apply,
            EFFECT_0, SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL_OR_REAPPLY_MASK);
        AfterEffectRemove += AuraEffectRemoveFn(aura_area52_cobra_venom::Removed,
            EFFECT_0, SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL);
    }
};

class spell_area52_toxic_surge : public SpellScript
{
    PrepareSpellScript(spell_area52_toxic_surge);

    uint32 _poison = 0;
    uint32 _doses = 0;
    bool _landed = false;
    bool _consumed = false;

    bool Load() override
    {
        return Area52Locust::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr, Area52Locust::Locust);
    }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({3034, 984670, Area52Locust::DeadlyPoison}); }

    SpellCastResult Check()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        Unit* target = GetExplTargetUnit();
        if (!Area52Locust::Active(player, Area52Locust::Locust) || !target ||
            player->GetDistance(target) <= 5.0f ||
            !Area52Locust::OwnedPeriodic(player, target, Area52Locust::DeadlyPoison))
            return SPELL_FAILED_BAD_TARGETS;
        return SPELL_CAST_OK;
    }

    void Launch(SpellEffIndex)
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        Unit* target = GetHitUnit();
        Aura* poison = Area52Locust::OwnedPeriodic(player, target, Area52Locust::DeadlyPoison);
        if (!Area52Locust::Active(player, Area52Locust::Locust) || !target ||
            player->GetDistance(target) <= 5.0f || !poison)
        {
            SetEffectValue(0);
            return;
        }
        _poison = poison->GetId();
        _doses = std::min<uint32>(poison->GetStackAmount(), 5);
        float value = 2.0f * GetEffectValue() + int32(player->GetLevel()) - 20 +
            0.4f * player->GetTotalAttackPowerValue(RANGED_ATTACK) +
            0.2f * player->SpellBaseDamageBonusDone(SPELL_SCHOOL_MASK_NATURE);
        SpellInfo const* doses = sSpellMgr->GetSpellInfo(984670);
        AddPct(value, _doses * doses->Effects[target->IsPlayer() ? EFFECT_1 : EFFECT_0].CalcValue(player));
        SetEffectValue(int32(std::max(value, 0.0f)));
    }

    void Before(SpellMissInfo miss) { _landed = miss == SPELL_MISS_NONE; }

    void Consume()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        Unit* target = GetHitUnit();
        if (_consumed || !_landed || !_doses || !target ||
            !Area52Locust::Active(player, Area52Locust::Locust))
            return;
        _consumed = true;
        if (Aura* poison = target->GetAura(_poison, player->GetGUID()))
            poison->ModStackAmount(-int32(std::min<uint32>(_doses, poison->GetStackAmount())));
    }

    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_area52_toxic_surge::Check);
        OnEffectLaunchTarget += SpellEffectFn(spell_area52_toxic_surge::Launch, EFFECT_0, SPELL_EFFECT_SCHOOL_DAMAGE);
        BeforeHit += BeforeSpellHitFn(spell_area52_toxic_surge::Before);
        AfterHit += SpellHitFn(spell_area52_toxic_surge::Consume);
    }
};

class spell_area52_locust_swarm : public SpellScript
{
    PrepareSpellScript(spell_area52_locust_swarm);

    bool Load() override
    {
        return Area52Locust::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr, Area52Locust::Locust);
    }

    bool Validate(SpellInfo const*) override { return ValidateSpellInfo({984678}); }

    void Hit()
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!Area52Locust::Active(player, Area52Locust::Locust) ||
            !Area52Locust::OwnedPeriodic(player, GetHitUnit(), Area52Locust::SerpentSting))
            return;
        SpellInfo const* increase = sSpellMgr->GetSpellInfo(984678);
        if (increase)
        {
            int32 damage = GetHitDamage();
            AddPct(damage, increase->Effects[EFFECT_0].CalcValue(player));
            SetHitDamage(damage);
        }
    }

    void Register() override
    {
        OnHit += SpellHitFn(spell_area52_locust_swarm::Hit);
    }
};

bool HasArea52LocustHandler(uint32 spell, char const* name, bool aura)
{
    bool found = false;
    if (aura)
    {
        std::list<AuraScript*> scripts;
        sScriptMgr->CreateAuraScripts(spell, scripts);
        for (auto* script : scripts)
        {
            found |= *script->_GetScriptName() == name;
            delete script;
        }
    }
    else
    {
        std::list<SpellScript*> scripts;
        sScriptMgr->CreateSpellScripts(spell, scripts);
        for (auto* script : scripts)
        {
            found |= *script->_GetScriptName() == name;
            delete script;
        }
    }
    return found;
}

bool HasArea52LocustHandlers(uint32 enchant)
{
    using namespace Area52Locust;
    if (enchant == WildWrath)
    {
        for (uint32 helper : {WrathBuff, WrathMana, WrathRefresh, 984928u})
            if (!sSpellMgr->GetSpellInfo(helper))
                return false;
        SpellInfo const* buff = sSpellMgr->GetSpellInfo(WrathBuff);
        return buff->Effects[EFFECT_2].ApplyAuraName == SPELL_AURA_ADD_FLAT_MODIFIER &&
            buff->Effects[EFFECT_2].MiscValue == SPELLMOD_CRITICAL_CHANCE;
    }
    if (enchant == PoisonBomb)
        return sSpellMgr->GetSpellInfo(BombCooldown) && sSpellMgr->GetSpellInfo(2818) &&
            HasArea52LocustHandler(Bomb, "spell_area52_poison_bomb", false) &&
            HasArea52LocustHandler(Bomb, "aura_area52_poison_bomb", true) &&
            HasArea52LocustHandler(BombPulse, "spell_area52_poison_bomb", false);
    if (enchant == Locust)
    {
        for (uint32 helper : {LocustCooldown, LocustSwarm, WildQuiver, ToxicSurge, ToxicAmmo,
            DeadlyPoison, InstantPoison, 3034u, 3043u, 3045u, 984670u, 984678u})
            if (!sSpellMgr->GetSpellInfo(helper))
                return false;
        for (uint32 rank : LocustRanks)
            if (!sSpellMgr->GetSpellInfo(rank))
                return false;
        return HasArea52LocustHandler(LocustSwarm, "spell_area52_locust_swarm", false) &&
            HasArea52LocustHandler(ToxicSurge, "spell_area52_toxic_surge", false);
    }
    if (enchant == Expunge)
        return sSpellMgr->GetSpellInfo(VenomBurst) &&
            HasArea52LocustHandler(CobraVenom, "aura_area52_cobra_venom", true);
    return false;
}
