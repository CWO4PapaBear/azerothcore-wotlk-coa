#include "Area52Carnage.h"

namespace Area52Carnage
{
bool CastRegistered = false;
bool UnitRegistered = false;

bool Relevant(uint32 spell)
{
    return std::find(Rend.begin(), Rend.end(), spell) != Rend.end() || spell == 5487 || spell == 9634 ||
        spell == 5229 || spell == 56636 || spell == 56637 || spell == 56638;
}

bool Equipped(Player* player)
{
    return player && AscensionFreePick::Applies(player) &&
        AscensionMysticEnchant::CollectionLoaded(player) &&
        AscensionMysticEnchant::GrantsActive(player, Enchant) &&
        player->GetAura(Enchant, player->GetGUID());
}

bool Active(Player* player)
{
    return Equipped(player) && player->IsInWorld() && player->IsAlive() &&
        player->GetCharmerGUID().IsEmpty() && (player->GetShapeshiftForm() == FORM_BEAR ||
            player->GetShapeshiftForm() == FORM_DIREBEAR);
}

void Clear(Player* player)
{
    if (!player)
        return;
    for (uint32 helper : {Transform, Blood, Heal, 986023u, 986034u, 990044u})
        player->RemoveAurasDueToSpell(helper, player->GetGUID());
}

void NormalizeAction(Player* player, uint32& action)
{
    if (!player || !AscensionFreePick::Applies(player) || action < 986011 || action >= 986011 + Rend.size())
        return;
    uint32 const original = Rend[action - 986011];
    if (player->HasActiveSpell(original))
        action = original;
}

void Synchronize(Player* player)
{
    if (!player)
        return;
    bool const equipped = Equipped(player);
    bool const bear = player->GetShapeshiftForm() == FORM_BEAR ||
        player->GetShapeshiftForm() == FORM_DIREBEAR;
    for (uint32 index = 0; index < Rend.size(); ++index)
    {
        uint32 const replacement = 986011 + index;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(replacement);
        bool const enabled = equipped && bear && info && player->HasActiveSpell(Rend[index]);
        bool const changingGrant = enabled ? !player->HasSpell(replacement) :
            player->HasSpell(replacement) && !AscensionMysticEnchant::HasIndependentGrant(player, replacement, Enchant);
        bool const registered = player->GetRegisteredTemporarySpellReplacement(Rend[index]) == replacement;
        bool const changing = changingGrant || enabled != registered;
        if (changing)
            sScriptMgr->OnPlayerTemporarySpellRemoveNotice(player, replacement, false);
        if (!enabled && registered)
            player->SetTemporarySpellReplacement(Rend[index], 0);
        AscensionMysticEnchant::SetGrantedSpell(player, Enchant, replacement, enabled);
        if (enabled)
            player->SetTemporarySpellReplacement(Rend[index], replacement);
        if (changing)
            sScriptMgr->OnPlayerTemporarySpellRemoveNotice(player, replacement, true);
    }
    if (!equipped || !player->IsInWorld() || !player->IsAlive() || !player->GetCharmerGUID().IsEmpty())
        Clear(player);
}

void AddBlood(Player* player)
{
    if (!Active(player) || player->GetAura(Transform, player->GetGUID()))
        return;
    player->CastSpell(player, Blood, true);
    if (Aura* blood = player->GetAura(Blood, player->GetGUID()); blood && blood->GetStackAmount() >= 12)
        player->CastSpell(player, Transform, true);
}

void Before(Spell* spell, Unit* caster, SpellInfo const* info)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    if (!spell || spell->IsTriggered() || !Active(player) || !player->HasActiveSpell(56638) || !info ||
        !player->MatchesSpellInteraction(info->Id, 779) ||
        !player->GetAura(Taste, player->GetGUID()) || spell->GetScriptValue(Enchant))
        return;
    spell->SetScriptValue(Enchant, 1);
    player->RemoveAurasDueToSpell(Taste, player->GetGUID());
}

void Hit(Spell* spell, Unit* target, uint8 miss, uint32 damage)
{
    Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!spell || !target || miss != SPELL_MISS_NONE || !damage || !Active(player) ||
        target == player || player->IsFriendlyTo(target))
        return;
    if (player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 779) && spell->GetScriptValue(Enchant))
    {
        target->AddThreat(player, float(damage) * 0.33f, spell->GetSpellSchoolMask(), spell->GetSpellInfo());
        AddBlood(player);
    }
    else if (player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 6807) &&
        !spell->IsTriggered() && roll_chance_i(50))
        AddBlood(player);
}

void Tick(Unit* target, Unit* attacker, uint32 damage, SpellInfo const* info)
{
    Player* player = attacker ? attacker->ToPlayer() : nullptr;
    if (!target || !damage || !info || info->Id < 986011 || info->Id > 986020 ||
        !Active(player) || !player->HasActiveSpell(info->Id) || !target->ToCreature() || target->IsControlledByPlayer() ||
        target == player || player->IsFriendlyTo(target))
        return;
    if (roll_chance_i(20))
        AddBlood(player);
}

bool CanHeal(Player* player, Unit* attacker, uint32 damage)
{
    return Active(player) && attacker && attacker != player && damage &&
        player->GetHealthPct() < 50.0f && player->GetAura(Blood, player->GetGUID()) &&
        !player->HasSpellCooldown(Heal);
}

void HealBlood(Player* player)
{
    player->AddSpellCooldown(Heal, 0, 10000);
    if (player->CastSpell(player, Heal, true) != SPELL_CAST_OK)
        player->RemoveSpellCooldown(Heal, false);
}

bool Bound(uint32 spell, char const* name)
{
    std::list<AuraScript*> scripts;
    sScriptMgr->CreateAuraScripts(spell, scripts);
    bool found = false;
    for (AuraScript* script : scripts)
    {
        found |= *script->_GetScriptName() == name;
        delete script;
    }
    return found;
}

bool Ready()
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Enchant);
    SpellInfo const* blood = sSpellMgr->GetSpellInfo(Blood);
    SpellInfo const* heal = sSpellMgr->GetSpellInfo(Heal);
    SpellInfo const* transform = sSpellMgr->GetSpellInfo(Transform);
    SpellInfo const* pulse = sSpellMgr->GetSpellInfo(Pulse);
    if (!CastRegistered || !UnitRegistered || !sSpellMgr->GetSpellInfo(Enchant) ||
        !sSpellMgr->GetSpellProcEntry(Blood) || !Bound(Blood, "aura_area52_carnage_blood") ||
        !Bound(Transform, "aura_area52_carnage_transform"))
        return false;
    if (!blood || !heal || !transform || !pulse || root->StackAmount != 1 || root->ProcFlags ||
        !root->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) ||
        root->Effects[EFFECT_1].IsEffect() || root->Effects[EFFECT_2].IsEffect() ||
        blood->StackAmount != 12 || blood->Effects[EFFECT_0].TriggerSpell != Heal ||
        !heal->Effects[EFFECT_0].IsAura(SPELL_AURA_PERIODIC_HEAL) ||
        heal->Effects[EFFECT_0].Amplitude != 1000 || heal->GetDuration() != 3000 ||
        heal->Effects[EFFECT_1].Effect != SPELL_EFFECT_ASCENSION_MODIFY_AURA_STACKS_2 ||
        heal->Effects[EFFECT_1].MiscValue != Blood || heal->Effects[EFFECT_1].CalcValue(nullptr) != -1 ||
        transform->GetDuration() != 3000 || transform->Effects[EFFECT_1].Amplitude != 1000 ||
        transform->Effects[EFFECT_1].TriggerSpell != Pulse || pulse->BaseLevel || pulse->SpellLevel ||
        pulse->Effects[EFFECT_0].RealPointsPerLevel != 7.0f)
        return false;
    for (uint32 spell : {Transform, Pulse, Blood, Heal, Taste})
        if (!sSpellMgr->GetSpellInfo(spell))
            return false;
    for (uint32 index = 0; index < Rend.size(); ++index)
        if (!sSpellMgr->GetSpellInfo(986011 + index) ||
            !Bound(986011 + index, "spell_warr_rend"))
            return false;
    return true;
}
}

class area52_carnage_metadata : public GlobalScript
{
public:
    area52_carnage_metadata() : GlobalScript("area52_carnage_metadata", {GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR}) { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == Area52Carnage::Enchant)
        {
            info->ProcFlags = 0;
            info->Effects[EFFECT_1].Effect = 0;
            info->Effects[EFFECT_2].Effect = 0;
        }
        if (info->Id == Area52Carnage::Blood)
        {
            info->AttributesEx2 |= SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED;
            info->ProcFlags = TAKEN_HIT_PROC_FLAG_MASK;
            info->ProcChance = 100;
        }
    }
};

class area52_carnage_casts : public AllSpellScript
{
public:
    area52_carnage_casts() : AllSpellScript("area52_carnage_casts",
        {ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_HIT_RESULT})
    {
        Area52Carnage::CastRegistered = true;
    }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        Area52Carnage::Before(spell, caster, info);
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        Area52Carnage::Hit(spell, target, miss, damage);
    }
};

class area52_carnage_units : public UnitScript
{
public:
    area52_carnage_units() : UnitScript("area52_carnage_units", true,
        {UNITHOOK_ON_PERIODIC_DAMAGE_RESULT, UNITHOOK_ON_UNIT_DEATH, UNITHOOK_ON_UNIT_SET_SHAPESHIFT_FORM})
    {
        Area52Carnage::UnitRegistered = true;
    }

    void OnPeriodicDamageResult(Unit* target, Unit* attacker, uint32 damage, SpellInfo const* info) override
    {
        Area52Carnage::Tick(target, attacker, damage, info);
    }

    void OnUnitDeath(Unit* unit, Unit*) override
    {
        Area52Carnage::Clear(unit->ToPlayer());
    }

    void OnUnitSetShapeshiftForm(Unit* unit, uint8) override
    {
        Area52Carnage::Synchronize(unit->ToPlayer());
    }
};

class aura_area52_carnage_blood : public AuraScript
{
    PrepareAuraScript(aura_area52_carnage_blood);

    bool Check(ProcEventInfo& event)
    {
        if (GetCasterGUID() != GetTarget()->GetGUID())
            return false;
        DamageInfo const* damage = event.GetDamageInfo();
        return damage && Area52Carnage::CanHeal(GetTarget()->ToPlayer(), event.GetActor(), damage->GetDamage());
    }

    void Handle(AuraEffect const*, ProcEventInfo& event)
    {
        PreventDefaultAction();
        DamageInfo const* damage = event.GetDamageInfo();
        if (GetCasterGUID() == GetTarget()->GetGUID() && damage &&
            Area52Carnage::CanHeal(GetTarget()->ToPlayer(), event.GetActor(), damage->GetDamage()))
            Area52Carnage::HealBlood(GetTarget()->ToPlayer());
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_carnage_blood::Check);
        OnEffectProc += AuraEffectProcFn(aura_area52_carnage_blood::Handle, EFFECT_0, SPELL_AURA_PROC_TRIGGER_SPELL);
    }
};

class aura_area52_carnage_transform : public AuraScript
{
    PrepareAuraScript(aura_area52_carnage_transform);

    void Apply(AuraEffect const*, AuraEffectHandleModes)
    {
        Player* player = GetTarget()->ToPlayer();
        if (Area52Carnage::Active(player) && GetCasterGUID() == player->GetGUID() && player->HasSpell(5229))
            player->CastSpell(player, 5229, true);
    }

    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(aura_area52_carnage_transform::Apply, EFFECT_0,
            SPELL_AURA_MOD_DAMAGE_PERCENT_TAKEN, AURA_EFFECT_HANDLE_REAL);
    }
};
