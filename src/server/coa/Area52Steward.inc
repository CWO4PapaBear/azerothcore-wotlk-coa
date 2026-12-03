/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#include "Area52Steward.h"
#include "Area52StewardRules.h"

namespace Area52Steward
{
namespace
{
struct State : DataMap::Base
{
    std::uint64_t Generation = 0;
    bool Active = false;
    std::set<ObjectGuid> Targets;
};
State& GetState(Player* player)
{
    return *player->CustomData.GetDefault<State>("Area52Steward");
}
}

bool Active(Player* player)
{
    return AscensionFreePick::Applies(player) && player->HasAura(Enchant) &&
        AscensionMysticEnchant::GrantsActive(player, Enchant);
}

bool HasRequiredAbility(Player* player, uint32 required)
{
    if (!player)
        return false;
    for (SpellInfo const* rank = sSpellMgr->GetSpellInfo(required); rank; rank = rank->GetNextRankSpell())
        if (player->HasActiveSpell(rank->Id))
            return true;
    return false;
}

bool IndependentHelper(Player* player, uint32 helper)
{
    if (AscensionMysticEnchant::HasIndependentGrant(player, helper, Enchant))
        return true;
    uint32 const parent = helper == Aligned ? Align :
        (helper == TimeBind || helper == TimeBound) ? TimeBind : 0;
    return parent && AscensionMysticEnchant::HasIndependentGrant(player, parent, Enchant);
}

bool CanMaintainHelper(Player* player, uint32 helper)
{
    if (!AscensionFreePick::Applies(player))
        return false;
    if (IndependentHelper(player, helper))
        return true;
    if (!Active(player))
        return false;
    if (helper == Aligned)
        return HasRequiredAbility(player, 8921);
    if (helper == TimeBind || helper == TimeBound)
        return HasRequiredAbility(player, 139);
    return true;
}

void Synchronize(Player* player)
{
    if (!AscensionFreePick::Applies(player) || !player->IsInWorld() || !AscensionMysticEnchant::CollectionLoaded(player))
        return;
    if (!player->IsAlive() || !player->HasActiveSpell(54488) || !player->HasAura(54488) ||
        !AscensionMysticEnchant::GrantsActive(player, 944401) || player->HasAura(944402))
        player->RemoveAurasDueToSpell(944403, player->GetGUID());
    State& state = GetState(player);
    bool const active = Active(player);
    if (state.Active != active)
    {
        state.Active = active;
        ++state.Generation;
    }
    for (uint32 helper : {Distortion, Eternity, 986172u, Aligned, TimeBind, TimeBound})
        if (!CanMaintainHelper(player, helper))
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
    for (auto itr = state.Targets.begin(); itr != state.Targets.end();)
    {
        Unit* target = ObjectAccessor::GetUnit(*player, *itr);
        if (target)
            for (uint32 helper : {Aligned, TimeBind, TimeBound})
                if (!CanMaintainHelper(player, helper))
                    target->RemoveAurasDueToSpell(helper, player->GetGUID());
        bool const present = target && (target->GetAura(Aligned, player->GetGUID()) ||
            target->GetAura(TimeBind, player->GetGUID()) || target->GetAura(TimeBound, player->GetGUID()));
        if (!present)
            itr = state.Targets.erase(itr);
        else
            ++itr;
    }
}

void Track(Player* player, Unit* target)
{
    if (!player || !target)
        return;
    Synchronize(player);
    auto& targets = GetState(player).Targets;
    for (auto itr = targets.begin(); itr != targets.end();)
    {
        Unit* existing = ObjectAccessor::GetUnit(*player, *itr);
        bool const present = existing && (existing->GetAura(Aligned, player->GetGUID()) ||
            existing->GetAura(TimeBind, player->GetGUID()) || existing->GetAura(TimeBound, player->GetGUID()));
        if (!present)
            itr = targets.erase(itr);
        else
            ++itr;
    }
    targets.insert(target->GetGUID());
}

bool TimingApplies(Player* player, unsigned spell)
{
    return AscensionFreePick::Applies(player) && spell == 54488 && player->HasActiveSpell(54488) &&
        player->HasAura(54488) && !player->HasAura(944402) &&
        AscensionMysticEnchant::GrantsActive(player, 944401);
}
bool PausesAlignedDuration(Aura const* aura)
{
    if (!aura || aura->GetId() != Aligned)
        return false;
    Player* player = aura->GetCaster() ? aura->GetCaster()->ToPlayer() : nullptr;
    if (!Active(player) || !player->IsAlive())
        return false;
    Spell* channel = player->GetCurrentSpell(CURRENT_CHANNELED_SPELL);
    return channel && channel->GetSpellInfo()->Id == SynchronizeSpell && channel->getState() != SPELL_STATE_FINISHED;
}

bool AlignHealingBonus(Player* caster, unsigned aura, unsigned spell)
{
    return (aura == TimeBind || aura == TimeBound) && CanMaintainHelper(caster, aura) && spell == Align;
}

void FinishCast(Player* player, uint32 spell, Unit* target)
{
    if (!Active(player) || !player->IsAlive())
        return;
    auto const cost = FindCost(spell);
    if (!cost || (!HasRequiredAbility(player, cost->Requires) &&
        !AscensionMysticEnchant::HasIndependentGrant(player, spell, Enchant)))
        return;
    Synchronize(player);
    Track(player, target);
    player->ModifyPower(POWER_ENERGY, -int32(cost->Energy));
    player->CastSpell(player, Distortion, true);
    if (spell == Align && target && target->GetAura(TimeBound, player->GetGUID()))
        player->CastSpell(player, Distortion, true);
    if (player->HasAura(52800))
        player->CastSpell(player, 59891, true);
    if (player->GetPower(POWER_ENERGY) != 0)
        return;
    Aura* distortion = player->GetAura(Distortion, player->GetGUID());
    uint32 const stacks = distortion ? distortion->GetStackAmount() : 0;
    if (!stacks)
        return;
    if (Aura* scale = player->AddAura(986172, player))
        scale->SetStackAmount(uint8(stacks));
    player->CastSpell(player, Wave, true);
    player->RemoveAurasDueToSpell(986172, player->GetGUID());
    player->RemoveAurasDueToSpell(Distortion, player->GetGUID());
    if (Aura* eternity = player->AddAura(Eternity, player))
    {
        int32 const duration = int32(stacks * 400);
        eternity->SetMaxDuration(duration);
        eternity->SetDuration(duration);
    }
}
}

class spell_area52_steward_parent : public SpellScript
{
    PrepareSpellScript(spell_area52_steward_parent);
    bool _finished = false;

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({986160, 986161, 986162, 986166, 986167, 986172, 986173, 59891});
    }

    bool Load() override
    {
        return Area52Steward::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr);
    }

    void Finish()
    {
        if (_finished)
            return;
        _finished = true;
        Area52Steward::FinishCast(GetCaster() ? GetCaster()->ToPlayer() : nullptr,
            GetSpellInfo()->Id, GetExplTargetUnit());
    }

    void Register() override
    {
        AfterCast += SpellCastFn(spell_area52_steward_parent::Finish);
    }
};

class spell_area52_steward_align_marker : public SpellScript
{
    PrepareSpellScript(spell_area52_steward_align_marker);

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Align(SpellEffIndex index)
    {
        if (GetSpellInfo()->Id != Area52Steward::Align)
            return;
        PreventHitDefaultEffect(index);
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        Unit* target = GetHitUnit();
        if (Area52Steward::Active(player) && target && target->IsAlive() && player->IsValidAssistTarget(target))
        {
            Area52Steward::Track(player, target);
            player->AddAura(Area52Steward::Aligned, target);
        }
    }


    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_area52_steward_align_marker::Align,
            EFFECT_2, SPELL_EFFECT_SCRIPT_EFFECT);
    }
};
class spell_area52_steward_energy : public SpellScript
{
    PrepareSpellScript(spell_area52_steward_energy);

    bool Load() override
    {
        return Area52Steward::Active(GetCaster() ? GetCaster()->ToPlayer() : nullptr);
    }

    void Consume(SpellEffIndex index)
    {
        if (GetHitUnit() == GetCaster())
            PreventHitDefaultEffect(index);
    }

    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_area52_steward_energy::Consume, EFFECT_0, SPELL_EFFECT_POWER_BURN);
    }
};

class aura_area52_steward_timebind : public AuraScript
{
    PrepareAuraScript(aura_area52_steward_timebind);
    std::uint64_t _damage = 0;
    std::uint64_t _playerDamage = 0;
    std::uint64_t _generation = 0;

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Begin(AuraEffect const*, AuraEffectHandleModes)
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (!Area52Steward::CanMaintainHelper(player, Area52Steward::TimeBind))
            return;
        Area52Steward::Track(player, GetTarget());
        _generation = Area52Steward::GetState(player).Generation;
        _damage = 0;
        _playerDamage = 0;
    }

    void Record(ProcEventInfo& event)
    {
        PreventDefaultAction();
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        DamageInfo const* damage = event.GetDamageInfo();
        if (!Area52Steward::CanMaintainHelper(player, Area52Steward::TimeBind) ||
            (!Area52Steward::IndependentHelper(player, Area52Steward::TimeBind) &&
             _generation != Area52Steward::GetState(player).Generation) ||
            !damage || event.GetActionTarget() != GetTarget() || !damage->GetDamage())
            return;
        Unit* attacker = damage->GetAttacker();
        std::uint64_t& total = attacker && attacker != GetTarget() &&
            attacker->GetCharmerOrOwnerPlayerOrPlayerItself() ? _playerDamage : _damage;
        total += std::min<std::uint64_t>(damage->GetDamage(), std::numeric_limits<std::uint64_t>::max() - total);
    }

    void End(AuraEffect const*, AuraEffectHandleModes)
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        Unit* target = GetTarget();
        if (GetTargetApplication()->GetRemoveMode() != AURA_REMOVE_BY_EXPIRE || !Area52Steward::CanMaintainHelper(player, Area52Steward::TimeBind) ||
            (!Area52Steward::IndependentHelper(player, Area52Steward::TimeBind) &&
             _generation != Area52Steward::GetState(player).Generation) || !target || !target->IsAlive())
            return;
        long double const total = static_cast<long double>(_damage) * 0.30L +
            static_cast<long double>(_playerDamage) * 0.15L;
        int32 const tick = int32(std::min<long double>(total / 2.0L, INT32_MAX));
        _damage = _playerDamage = 0;
        player->CastCustomSpell(target, Area52Steward::TimeBound, &tick, nullptr, nullptr, true);
    }

    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(aura_area52_steward_timebind::Begin, EFFECT_0,
            SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL_OR_REAPPLY_MASK);
        OnProc += AuraProcFn(aura_area52_steward_timebind::Record);
        AfterEffectRemove += AuraEffectRemoveFn(aura_area52_steward_timebind::End, EFFECT_0,
            SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL);
    }
};

class aura_area52_steward_timebound : public AuraScript
{
    PrepareAuraScript(aura_area52_steward_timebound);

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Tick(AuraEffect const*)
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        if (player && (!player->IsInWorld() || !AscensionMysticEnchant::CollectionLoaded(player)))
            return;
        if (!Area52Steward::CanMaintainHelper(player, Area52Steward::TimeBound))
        {
            PreventDefaultAction();
            Remove();
        }
    }

    void Register() override
    {
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_area52_steward_timebound::Tick,
            EFFECT_0, SPELL_AURA_PERIODIC_HEAL);
    }
};

class spell_area52_steward_synchronize : public SpellScript
{
    PrepareSpellScript(spell_area52_steward_synchronize);

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Select(std::list<WorldObject*>& targets)
    {
        Player* player = GetCaster() ? GetCaster()->ToPlayer() : nullptr;
        targets.remove_if([player](WorldObject* object)
        {
            Unit* target = object->ToUnit();
            return !Area52Steward::Active(player) || !target ||
                (!target->GetAura(Area52Steward::Aligned, player->GetGUID()) &&
                 !target->GetAura(Area52Steward::TimeBound, player->GetGUID()));
        });
    }

    void Register() override
    {
        OnObjectAreaTargetSelect += SpellObjectAreaTargetSelectFn(spell_area52_steward_synchronize::Select,
            EFFECT_0, TARGET_UNIT_SRC_AREA_ALLY);
    }
};

class aura_area52_impeccable_timing : public AuraScript
{
    PrepareAuraScript(aura_area52_impeccable_timing);

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Tick(AuraEffect const*)
    {
        PreventDefaultAction();
        Player* player = GetTarget() ? GetTarget()->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player))
            return;
        if (AscensionMysticEnchant::GrantsActive(player, 944401) && player->HasActiveSpell(54488) && player->HasAura(54488) &&
            !player->HasAura(944402))
        {
            if (!player->HasAura(944403))
                player->CastSpell(player, 944403, true);
        }
        else
            player->RemoveAurasDueToSpell(944403, player->GetGUID());
    }

    void End(AuraEffect const*, AuraEffectHandleModes)
    {
        if (Unit* owner = GetTarget())
            owner->RemoveAurasDueToSpell(944403, owner->GetGUID());
    }

    void Register() override
    {
        OnEffectPeriodic += AuraEffectPeriodicFn(aura_area52_impeccable_timing::Tick,
            EFFECT_0, SPELL_AURA_PERIODIC_TRIGGER_SPELL);
        AfterEffectRemove += AuraEffectRemoveFn(aura_area52_impeccable_timing::End,
            EFFECT_0, SPELL_AURA_PERIODIC_TRIGGER_SPELL, AURA_EFFECT_HANDLE_REAL);
    }
};

class aura_area52_arcane_motes : public AuraScript
{
    PrepareAuraScript(aura_area52_arcane_motes);

    bool Load() override { return Area52MysticRealm::UsesFreePickEngine(); }

    void Proc(ProcEventInfo& event)
    {
        PreventDefaultAction();
        Player* player = GetTarget() ? GetTarget()->ToPlayer() : nullptr;
        SpellInfo const* spell = event.GetSpellInfo();
        DamageInfo const* damage = event.GetDamageInfo();
        if (!AscensionFreePick::Applies(player) || event.GetActor() != player || !spell || !damage ||
            !damage->GetDamage() || !AscensionMysticEnchant::GrantsActive(player, 81389))
            return;
        bool missile = false;
        for (SpellInfo const* rank = sSpellMgr->GetSpellInfo(5143); rank; rank = rank->GetNextRankSpell())
            for (auto const& effect : rank->GetEffects())
                if (effect.ApplyAuraName == SPELL_AURA_PERIODIC_TRIGGER_SPELL && effect.TriggerSpell == spell->Id)
                    missile = true;
        if (missile || player->MatchesSpellInteraction(spell->Id, 44425))
            player->CastSpell(player, 81390, true);
    }

    void Register() override { OnProc += AuraProcFn(aura_area52_arcane_motes::Proc); }
};

class area52_steward_metadata : public GlobalScript
{
public:
    area52_steward_metadata() : GlobalScript("area52_steward_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == 944403)
        {
            info->DurationEntry = sSpellDurationStore.LookupEntry(21);
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
        }
        if (info->Id == Area52Steward::Aligned)
            info->DurationEntry = sSpellDurationStore.LookupEntry(31);
        if (info->Id == Area52Steward::SynchronizeSpell)
            info->Effects[EFFECT_0].Amplitude = 1000;
        if (info->Id == Area52Steward::TimeBind || info->Id == Area52Steward::TimeBound)
            info->Effects[EFFECT_2].ApplyAuraName = SPELL_AURA_MOD_HEALING_RECEIVED;
    }
};
