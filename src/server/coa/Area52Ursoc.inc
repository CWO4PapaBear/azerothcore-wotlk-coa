namespace Area52Ursoc
{
constexpr uint32 Enchant = 984310;
constexpr uint32 Helper = 984311;
constexpr uint32 Cooldown = 984312;
constexpr uint32 Enrage = 5229;
bool CastRegistered = false;

bool Authorized(Player const* player)
{
    return player && player->IsInWorld() && player->IsAlive() && AscensionFreePick::Applies(player) &&
        AscensionMysticEnchant::CollectionLoaded(const_cast<Player*>(player)) &&
        AscensionMysticEnchant::GrantsActive(player, Enchant) &&
        player->GetAura(Enchant, player->GetGUID());
}

void Clear(Player* player)
{
    if (!player)
        return;
    bool const independent = player->HasSpell(Helper) && (!AscensionFreePick::Applies(player) ||
        AscensionMysticEnchant::HasIndependentGrant(player, Helper, Enchant));
    if (!independent)
        player->RemoveAurasDueToSpell(Helper, player->GetGUID());
}

void Synchronize(Player* player)
{
    if (!Authorized(player) || !player->GetAura(Enrage, player->GetGUID()))
    {
        Clear(player);
        return;
    }
    if (!player->GetAura(Helper, player->GetGUID()))
        player->CastSpell(player, Helper, true);
}

void Cast(Spell* spell, Unit* caster, SpellInfo const* info)
{
    Player* player = caster ? caster->ToPlayer() : nullptr;
    if (!spell || spell->IsTriggered() || !Authorized(player) || !info ||
        spell->GetScriptValue(Cooldown))
        return;
    bool eligible = info->IsAffected(SPELLFAMILY_DRUID, flag96(0x800, 0x140, 0));
    for (uint32 original : {6807u, 33876u, 33878u, 33745u, 33917u})
        eligible |= player->MatchesSpellInteraction(info->Id, original);
    if (!eligible)
        return;
    spell->SetScriptValue(Cooldown, 1);
    if (player->HasSpellCooldown(Enrage))
        player->CastSpell(player, Cooldown, true);
}

bool Ready()
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Enchant);
    SpellInfo const* helper = sSpellMgr->GetSpellInfo(Helper);
    SpellInfo const* cooldown = sSpellMgr->GetSpellInfo(Cooldown);
    if (!CastRegistered || !root || !helper || !cooldown ||
        !root->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) || root->ProcFlags ||
        cooldown->Effects[EFFECT_0].Effect != SPELL_EFFECT_ASCENSION_MODIFY_COOLDOWN ||
        cooldown->Effects[EFFECT_0].MiscValue != Enrage)
        return false;
    std::list<AuraScript*> scripts;
    sScriptMgr->CreateAuraScripts(Enrage, scripts);
    bool found = false;
    for (AuraScript* script : scripts)
    {
        found |= *script->_GetScriptName() == "aura_area52_ursoc_enrage";
        delete script;
    }
    return found;
}
}

class area52_ursoc_metadata : public GlobalScript
{
public:
    area52_ursoc_metadata() : GlobalScript("area52_ursoc_metadata", {GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR}) { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!Area52MysticRealm::UsesFreePickEngine() || info->Id != Area52Ursoc::Enchant)
            return;
        info->ProcFlags = 0;
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
        info->Effects[EFFECT_0].TriggerSpell = 0;
    }
};

class area52_ursoc_casts : public AllSpellScript
{
public:
    area52_ursoc_casts() : AllSpellScript("area52_ursoc_casts", {ALLSPELLHOOK_ON_CAST})
    {
        Area52Ursoc::CastRegistered = true;
    }

    void OnSpellCast(Spell* spell, Unit* caster, SpellInfo const* info, bool) override
    {
        Area52Ursoc::Cast(spell, caster, info);
    }
};

class aura_area52_ursoc_enrage : public AuraScript
{
    PrepareAuraScript(aura_area52_ursoc_enrage);

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({Area52Ursoc::Enchant, Area52Ursoc::Helper, Area52Ursoc::Cooldown});
    }

    void Apply(AuraEffect const*, AuraEffectHandleModes)
    {
        if (GetCasterGUID() == GetTarget()->GetGUID())
            Area52Ursoc::Synchronize(GetTarget()->ToPlayer());
    }

    void Remove(AuraEffect const*, AuraEffectHandleModes)
    {
        if (GetCasterGUID() == GetTarget()->GetGUID())
            Area52Ursoc::Clear(GetTarget()->ToPlayer());
    }

    void Register() override
    {
        AfterEffectApply += AuraEffectApplyFn(aura_area52_ursoc_enrage::Apply, EFFECT_0,
            SPELL_AURA_PERIODIC_ENERGIZE, AURA_EFFECT_HANDLE_REAL_OR_REAPPLY_MASK);
        AfterEffectRemove += AuraEffectRemoveFn(aura_area52_ursoc_enrage::Remove, EFFECT_0,
            SPELL_AURA_PERIODIC_ENERGIZE, AURA_EFFECT_HANDLE_REAL);
    }
};
