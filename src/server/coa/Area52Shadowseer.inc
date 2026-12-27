namespace Area52Shadowseer
{
constexpr uint32 Pure = 977713;
constexpr uint32 PureStacks = 977715;
constexpr uint32 Mindburn = 977859;
constexpr uint32 Dusk = 414494;
constexpr uint32 DuskStacks = 414497;
constexpr uint32 DuskDamage = 414495;
constexpr uint32 DuskCorruption = 414499;
constexpr uint32 Darkness = 965738;
bool Registered = false;
bool MetadataEnabled = false;

bool Active(Player* player, uint32 enchant)
{
    return player && AscensionFreePick::Applies(player) && player->HasAura(enchant) &&
        AscensionMysticEnchant::GrantsActive(player, enchant);
}

bool Matches(Player* player, SpellInfo const* info, uint32 root)
{
    return player && info && player->MatchesSpellInteraction(info->Id, root);
}

bool Knows(Player* player, uint32 root)
{
    if (!player)
        return false;
    std::set<uint32> visited;
    for (uint32 rank = sSpellMgr->GetFirstSpellInChain(root); rank && visited.insert(rank).second;
        rank = sSpellMgr->GetNextSpellInChain(rank))
        if (player->HasActiveSpell(rank))
            return true;
    return false;
}

bool DuskActive(Player* player)
{
    return Active(player, Dusk) && Knows(player, 17877) && Knows(player, 172);
}

bool MindburnActive(Player* player)
{
    return Active(player, Mindburn) && player->HasActiveSpell(15308) && Knows(player, 17877);
}

uint32 CorruptionPayload(Player* player)
{
    SpellInfo const* helper = sSpellMgr->GetSpellInfo(DuskCorruption);
    uint32 payload = 0;
    uint32 family = 0;
    if (!helper)
        return 0;
    for (auto const& effect : helper->Effects)
    {
        if (effect.Effect != SPELL_EFFECT_ASCENSION_SPREAD_AURA_2 || effect.MiscValue != 1 ||
            effect.MiscValueB || !effect.TriggerSpell)
            continue;
        uint32 known = 0;
        std::set<uint32> visited;
        uint32 const root = sSpellMgr->GetFirstSpellInChain(effect.TriggerSpell);
        for (uint32 rank = root; rank && visited.insert(rank).second;
            rank = sSpellMgr->GetNextSpellInChain(rank))
            if (player->HasActiveSpell(rank))
                known = rank;
        if (!known)
            continue;
        if (family && family != root)
            return 0;
        family = root;
        payload = known;
    }
    return payload;
}

void ApplyCorruption(Player* player, Unit* target, uint8 miss)
{
    if (miss != SPELL_MISS_NONE || !target->IsAlive())
        return;
    if (uint32 payload = CorruptionPayload(player))
        player->CastSpell(target, payload, true);
}

bool DamagingCast(Spell* spell)
{
    SpellInfo const* info = spell->GetSpellInfo();
    return spell->GetCastTime() > 0 && (info->HasEffect(SPELL_EFFECT_SCHOOL_DAMAGE) ||
        info->HasEffect(SPELL_EFFECT_HEALTH_LEECH) || info->HasAura(SPELL_AURA_PERIODIC_DAMAGE) ||
        info->HasAura(SPELL_AURA_PERIODIC_LEECH));
}

bool Ready(uint32 enchant)
{
    SpellInfo const* info = sSpellMgr->GetSpellInfo(enchant);
    if (enchant == 966092)
        return Registered && info && info->StackAmount == 3 &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) && HasArea52DarkEmbraceHandlers();
    if (!Registered || !info || !info->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY))
        return false;
    if (enchant == Pure)
    {
        SpellInfo const* stacks = sSpellMgr->GetSpellInfo(PureStacks);
        SpellInfo const* crash = sSpellMgr->GetSpellInfo(977714);
        SpellInfo const* cooldown = sSpellMgr->GetSpellInfo(978011);
        SpellInfo const* fury = sSpellMgr->GetSpellInfo(30283);
        return stacks && stacks->StackAmount == 10 && crash && cooldown && fury &&
            !fury->Effects[EFFECT_2].Effect && fury->Effects[EFFECT_2].TriggerSpell == 977714 &&
            crash->HasAttribute(SPELL_ATTR0_CU_SHARE_DAMAGE);
    }
    if (enchant == Mindburn)
        return info->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) &&
            info->Effects[EFFECT_2].IsAura(SPELL_AURA_DUMMY) && sSpellMgr->GetSpellInfo(Darkness);
    if (enchant == Dusk)
    {
        SpellInfo const* stacks = sSpellMgr->GetSpellInfo(DuskStacks);
        SpellInfo const* damage = sSpellMgr->GetSpellInfo(DuskDamage);
        SpellInfo const* corruption = sSpellMgr->GetSpellInfo(DuskCorruption);
        return stacks && stacks->StackAmount == 5 && damage && corruption &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_ADD_FLAT_MODIFIER) &&
            stacks->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) &&
            stacks->Effects[EFFECT_2].IsAura(SPELL_AURA_DUMMY) &&
            damage->MaxAffectedTargets == 5 && corruption->MaxAffectedTargets == 5;
    }
    return false;
}

bool InnerFocusBlocks(Player* player, SpellInfo const* info, Spell const* cast)
{
    if (!AscensionFreePick::Applies(player) || !info ||
        (!player->HasAura(14751, player->GetGUID()) && (!cast || !cast->GetScriptValue(14751))))
        return false;
    for (uint32 root : {635u, 19750u, 32546u, 139u, 2060u, 2061u, 585u})
        if (Matches(player, info, root))
            return true;
    return false;
}

bool BackdraftClientTarget(Player* player, uint32 spell, uint32 operation)
{
    if ((spell != 54274 && spell != 54276 && spell != 54277) ||
        (operation != SPELLMOD_CASTING_TIME && operation != SPELLMOD_GLOBAL_COOLDOWN))
        return false;
    if (!player || !AscensionMysticEnchant::CollectionLoaded(player) ||
        !AscensionMysticEnchant::BuffSourcesReady(player))
        return false;
    AuraEffect const* castTime = player->GetAuraEffect(Dusk, EFFECT_1);
    return castTime && castTime->GetAmount() > 0 && DuskActive(player);
}

struct DuskClientModifiers : DataMap::Base
{
    bool Active = false;
};

void RefreshBackdraftClient(Player* player)
{
    if (!player->UsesAscensionSpellModifierLayout())
        return;
    bool const active = BackdraftClientTarget(player, 54274, SPELLMOD_CASTING_TIME);
    auto* state = player->CustomData.Get<DuskClientModifiers>("area52.shadowseer.dusk.client");
    if ((!state && !active) || (state && state->Active == active))
        return;
    if (!state)
        state = player->CustomData.GetDefault<DuskClientModifiers>("area52.shadowseer.dusk.client");
    state->Active = active;
    for (uint32 operation : {uint32(SPELLMOD_CASTING_TIME), uint32(SPELLMOD_GLOBAL_COOLDOWN)})
    {
        int32 total = 0;
        for (SpellModifier const* mod : player->GetSpellModList(operation))
        {
            if (mod->type != SPELLMOD_PCT)
                continue;
            SpellInfo const* info = sSpellMgr->GetSpellInfo(mod->spellId);
            if (!info)
                continue;
            bool applies = info->SpellFamilyName == SPELLFAMILY_WARLOCK &&
                ((mod->mask[0] & 0x00000080) || BackdraftClientTarget(player, mod->spellId, operation));
            if (info->SpellFamilyName != SPELLFAMILY_WARLOCK)
                applies = std::any_of(Area52SupplementalSpellMods::Entries.begin(),
                    Area52SupplementalSpellMods::Entries.end(), [mod, operation](auto const& entry)
                    {
                        return entry.Modifier == mod->spellId && entry.Operation == operation &&
                            entry.Family == SPELLFAMILY_WARLOCK && (entry.Mask[0] & 0x00000080);
                    });
            if (applies)
                total += mod->value;
        }
        player->SendSpellModifier(SMSG_SET_PCT_SPELL_MODIFIER, 7, uint8(operation), total, SPELLFAMILY_WARLOCK);
    }
}

void Synchronize(Player* player)
{
    if (!player || !player->IsInWorld())
        return;
    if (!AscensionFreePick::Applies(player) || !AscensionMysticEnchant::CollectionLoaded(player) ||
        !AscensionMysticEnchant::BuffSourcesReady(player))
    {
        RefreshBackdraftClient(player);
        return;
    }
    if (AuraEffect* castTime = player->GetAuraEffect(Dusk, EFFECT_1))
    {
        int32 const amount = DuskActive(player) ? castTime->GetSpellInfo()->Effects[EFFECT_1].CalcValue(player) : 0;
        if (castTime->GetAmount() != amount)
            castTime->ChangeAmount(amount);
    }
    RefreshBackdraftClient(player);
    for (auto const& pair : {std::pair<uint32, uint32>{Pure, PureStacks}, {Dusk, DuskStacks}})
        if (!(pair.first == Dusk ? DuskActive(player) : Active(player, pair.first)) &&
            !AscensionMysticEnchant::HasIndependentGrant(player, pair.second, pair.first))
            player->RemoveAurasDueToSpell(pair.second, player->GetGUID());
}
}

class area52_shadowseer_configuration final : public WorldScript
{
public:
    area52_shadowseer_configuration() : WorldScript("area52_shadowseer_configuration") { }

    void OnAfterConfigLoad(bool) override
    {
        Area52Shadowseer::MetadataEnabled = Area52MysticRealm::UsesFreePickEngine();
    }
};

class area52_shadowseer_metadata : public GlobalScript
{
public:
    area52_shadowseer_metadata() : GlobalScript("area52_shadowseer_metadata",
        {GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR, GLOBALHOOK_ON_IS_AFFECTED_BY_SPELL_MOD_CHECK}) { }

    bool OnIsAffectedBySpellModCheck(SpellInfo const*, SpellInfo const* info, SpellModifier const* mod) override
    {
        if (!info || !mod || mod->type != SPELLMOD_PCT ||
            (mod->spellId != 54274 && mod->spellId != 54276 && mod->spellId != 54277) ||
            (mod->op != SPELLMOD_CASTING_TIME && mod->op != SPELLMOD_GLOBAL_COOLDOWN) || !mod->ownerAura)
            return true;
        Unit* owner = mod->ownerAura->GetUnitOwner();
        Player* player = owner ? owner->ToPlayer() : nullptr;
        return !(Area52Shadowseer::BackdraftClientTarget(player, mod->spellId, uint32(mod->op)) &&
            Area52Shadowseer::Matches(player, info, 17877));
    }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!Area52Shadowseer::MetadataEnabled)
            return;
        using namespace Area52Shadowseer;
        if (info->Id == 15407 || info->Id == 17311 || info->Id == 17312 || info->Id == 17313 ||
            info->Id == 17314 || info->Id == 18807 || info->Id == 25387 || info->Id == 48155 || info->Id == 48156)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_MOD_DECREASE_SPEED;
            info->Effects[EFFECT_0].BasePoints = -51;
            info->Effects[EFFECT_0].DieSides = 1;
            info->Effects[EFFECT_0].Mechanic = MECHANIC_SNARE;
        }

        if (info->Id == 760122 || info->Id == 760142 || info->Id == 760143 || info->Id == 760144 ||
            info->Id == 760145 || info->Id == 760146 || info->Id == 760147 || info->Id == 760148)
        {
            info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_DEST_TARGET_ENEMY);
        }

        if (info->Id == 603 || info->Id == 30910 || info->Id == 47867)
            info->AttributesEx5 |= SPELL_ATTR5_NOT_ON_PLAYER;

        if (info->Id == 6346)
        {
            info->ProcFlags = PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS | PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS |
                PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG | PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;
            info->ProcChance = 100;
            info->ProcCharges = 1;
            info->AttributesEx3 |= SPELL_ATTR3_CAN_PROC_FROM_PROCS;
        }

        if (info->Id == 48093)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_MOD_DAMAGE_PERCENT_DONE;
            info->Effects[EFFECT_0].BasePoints = 4;
            info->Effects[EFFECT_0].DieSides = 1;
            info->Effects[EFFECT_0].MiscValue = SPELL_SCHOOL_MASK_MAGIC;
        }

        if (info->Id == 60069 && info->Effects[EFFECT_0].IsAura(SPELL_AURA_OBS_MOD_POWER))
        {
            info->Effects[EFFECT_0].MiscValue = POWER_MANA;
        }

        if (info->Id == 15259 || info->Id == 15307 || info->Id == 15308)
        {
            info->Effects[EFFECT_0].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_CASTER);
            info->Effects[EFFECT_1].SpellClassMask = flag96(0x00808000, 0x00080000, 0x00000040);
        }
        if (info->Id == 965811 && info->Effects[EFFECT_0].Effect == SPELL_EFFECT_ENERGIZE &&
            info->Effects[EFFECT_0].MiscValue == POWER_MANA)
            info->Effects[EFFECT_0].Effect = SPELL_EFFECT_ASCENSION_RESTORE_BASE_MANA_PCT;
        if (info->Id == Darkness)
            info->ProcCharges = 1;
        if (info->Id == 917778 && info->Effects[EFFECT_0].IsAura(SPELL_AURA_ADD_PCT_MODIFIER) &&
            info->Effects[EFFECT_0].MiscValue == SPELLMOD_DAMAGE)
            info->Effects[EFFECT_0].SpellClassMask[2] |= 1;
        if (info->Id == 965910 && info->StackAmount == 3 &&
            info->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_ADD_PCT_MODIFIER))
            info->Effects[EFFECT_0].Effect = 0;
        if (info->Id == 14751)
            info->ProcFlags = 0;
        if (info->Id == 814751)
        {
            info->Effects[EFFECT_0].Effect = 0;
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_NONE;
            info->Effects[EFFECT_0].TriggerSpell = 0;
            info->ProcFlags = 0;
            info->ProcCharges = 0;
        }
        if (info->Id == Pure || info->Id == Mindburn || info->Id == Dusk)
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
        if (info->Id == Mindburn || info->Id == DuskStacks)
        {
            info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_2].ApplyAuraName = SPELL_AURA_DUMMY;
        }
        if (info->Id == DuskDamage || info->Id == DuskCorruption)
            info->AttributesEx2 |= SPELL_ATTR2_ALLOW_DEAD_TARGET;
        if (info->Id == Mindburn)
            info->Effects[EFFECT_2].TargetA = SpellImplicitTargetInfo(TARGET_UNIT_CASTER);
        if (info->Id == Dusk)
            info->Effects[EFFECT_2].ApplyAuraName = SPELL_AURA_DUMMY;
    }
};

class area52_shadowseer_casts : public AllSpellScript
{
public:
    area52_shadowseer_casts() : AllSpellScript("area52_shadowseer_casts",
        {ALLSPELLHOOK_ON_CAST, ALLSPELLHOOK_ON_CALCULATED_TARGET, ALLSPELLHOOK_ON_HIT_RESULT})
    {
        Area52Shadowseer::Registered = true;
    }

    void OnSpellCast(Spell* spell, Unit* caster, SpellInfo const* info, bool triggered) override
    {
        using namespace Area52Shadowseer;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) || !spell || triggered || spell->IsTriggered())
            return;
        if (Active(player, Pure) && (Matches(player, info, 686) || Matches(player, info, 17877) ||
            Matches(player, info, 32379)) && !spell->GetScriptValue(PureStacks))
        {
            spell->SetScriptValue(PureStacks, 1);
            player->CastSpell(player, PureStacks, true);
        }
        if (DuskActive(player) && DamagingCast(spell) && !spell->GetScriptValue(DuskStacks))
        {
            spell->SetScriptValue(DuskStacks, 1);
            player->CastSpell(player, DuskStacks, true);
        }
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& hit) override
    {
        using namespace Area52Shadowseer;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!target || !player || !AscensionFreePick::Applies(player) || hit.damage <= 0)
            return;
        if (Matches(player, spell->GetSpellInfo(), 8092) && spell->GetScriptValue(Darkness) == 30)
        {
            hit.damage = int32(std::min<int64>(int64(hit.damage) * 130 / 100,
                std::numeric_limits<int32>::max()));
            hit.damageBeforeTakenMods = int32(std::min<int64>(int64(hit.damageBeforeTakenMods) * 130 / 100,
                std::numeric_limits<int32>::max()));
            hit.area52AgilityCriticalDamage *= 1.3f;
        }
        if (!MindburnActive(player) || !Matches(player, spell->GetSpellInfo(), 17877))
            return;
        AuraEffect const* amount = player->GetAuraEffect(Mindburn,
            target->IsCharmedOwnedByPlayerOrPlayer() ? EFFECT_2 : EFFECT_1);
        if (!amount)
            return;
        float const factor = 1.0f + float(amount->GetAmount()) / 100.0f;
        hit.damage = int32(float(hit.damage) * factor);
        hit.damageBeforeTakenMods = int32(float(hit.damageBeforeTakenMods) * factor);
        hit.area52AgilityCriticalDamage *= factor;
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        using namespace Area52Shadowseer;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (player && target && AscensionFreePick::Applies(player) &&
            spell->GetScriptValue(14751) && !spell->GetScriptValue(814752) &&
            Matches(player, spell->GetSpellInfo(), 8092) && miss == SPELL_MISS_NONE &&
            target->IsAlive() && player->IsValidAttackTarget(target))
        {
            spell->SetScriptValue(814752, 1);
            player->CastSpell(target, 814752, true);
        }
        if (!player || !target || !AscensionFreePick::Applies(player) ||
            !Matches(player, spell->GetSpellInfo(), 17877))
            return;
        if (miss == SPELL_MISS_NONE && damage && Active(player, Pure) &&
            !target->IsCharmedOwnedByPlayerOrPlayer() && !spell->GetScriptValue(Pure))
        {
            spell->SetScriptValue(Pure, 1);
            SpellInfo const* amount = sSpellMgr->GetSpellInfo(978011);
            if (amount)
            {
                int32 const delta = -std::abs(amount->Effects[EFFECT_0].CalcValue(player));
                std::vector<uint32> cooldowns;
                for (auto const& [id, cooldown] : player->GetSpellCooldownMap())
                    if (player->MatchesSpellInteraction(id, 30283))
                        cooldowns.push_back(id);
                for (uint32 id : cooldowns)
                    player->ModifySpellCooldown(id, delta);
            }
        }
        if (miss == SPELL_MISS_NONE && damage && MindburnActive(player) && !spell->GetScriptValue(Mindburn))
        {
            spell->SetScriptValue(Mindburn, 1);
            player->CastSpell(player, Darkness, true);
        }
        if (spell->IsTriggered())
        {
            SpellInfo const* origin = spell->GetTriggeredByAuraSpellInfo();
            if (origin && origin->Id == DuskStacks && DuskActive(player) && !spell->GetScriptValue(Dusk))
            {
                spell->SetScriptValue(Dusk, 1);
                ApplyCorruption(player, target, miss);
            }
            return;
        }
        if (!DuskActive(player) || spell->GetScriptValue(Dusk))
            return;
        spell->SetScriptValue(Dusk, 1);
        Aura* stacks = player->GetAura(DuskStacks, player->GetGUID());
        bool const empowered = stacks && stacks->GetStackAmount() >= stacks->GetSpellInfo()->StackAmount;
        player->CastSpell(target, DuskDamage, true);
        if (empowered)
        {
            ApplyCorruption(player, target, miss);
            player->RemoveAurasDueToSpell(DuskStacks, player->GetGUID());
        }
    }
};

class area52_shadowseer_death_recoil : public AllSpellScript
{
public:
    area52_shadowseer_death_recoil() : AllSpellScript("area52_shadowseer_death_recoil",
        {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !target || !AscensionFreePick::Applies(player) || !target->IsAlive() ||
            miss != SPELL_MISS_NONE || !damage || spell->GetScriptValue(32409) ||
            !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 32379))
            return;
        spell->SetScriptValue(32409, 1);
        int32 amount = int32(std::min<uint32>(damage, uint32(std::numeric_limits<int32>::max())));
        constexpr uint32 PainAndSufferingIcon = 2874;
        if (AuraEffect const* reduction = player->GetDummyAuraEffect(SPELLFAMILY_PRIEST,
            PainAndSufferingIcon, EFFECT_1))
            AddPct(amount, reduction->GetAmount());
        if (amount > 0)
            player->CastCustomSpell(player, 32409, &amount, nullptr, nullptr, true);
    }
};

class aura_area52_darkness : public AuraScript
{
    PrepareAuraScript(aura_area52_darkness);

    bool CheckProc(ProcEventInfo& eventInfo)
    {
        Unit* owner = GetTarget();
        if (!AscensionFreePick::Applies(owner->ToPlayer()))
            return true;
        DamageInfo const* damage = eventInfo.GetDamageInfo();
        SpellInfo const* spell = eventInfo.GetSpellInfo();
        return eventInfo.GetActor() == owner && damage && damage->GetDamage() && spell &&
            spell->IsAffected(SPELLFAMILY_PRIEST, flag96(0x00808000, 0x00080000, 0x00000040));
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_darkness::CheckProc);
    }
};

class area52_shadowseer_periodic : public UnitScript
{
public:
    area52_shadowseer_periodic() : UnitScript("area52_shadowseer_periodic", true,
        {UNITHOOK_ON_PERIODIC_DAMAGE_RESULT}) { }

    void OnPeriodicDamageResult(Unit* target, Unit* caster, uint32 damage, SpellInfo const* info) override
    {
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!target || target == caster || !damage || !info || !AscensionFreePick::Applies(player) ||
            !player->MatchesSpellInteraction(info->Id, 589) || !sSpellMgr->GetSpellInfo(965811))
            return;
        for (uint32 rank : {47578u, 47577u, 47573u})
            if (player->HasActiveSpell(rank) && player->GetAura(rank, player->GetGUID()))
            {
                player->CastSpell(player, 965811, true);
                break;
            }
    }
};

class area52_shadowseer_pet_utility : public UnitScript
{
public:
    area52_shadowseer_pet_utility() : UnitScript("area52_shadowseer_pet_utility", true,
        {UNITHOOK_ON_AURA_APPLY, UNITHOOK_ON_AURA_REMOVE}) { }

    static bool ConsumesShadows(Unit* unit, Aura const* aura)
    {
        return unit && aura && unit->IsPet() && unit->GetEntry() == 1860 &&
            AscensionFreePick::Applies(unit->GetOwner() ? unit->GetOwner()->ToPlayer() : nullptr) &&
            aura->GetCasterGUID() == unit->GetGUID() && aura->GetId() != 17767 &&
            sSpellMgr->GetFirstSpellInChain(aura->GetId()) == 17767;
    }

    void OnAuraApply(Unit* unit, Aura* aura) override
    {
        if (ConsumesShadows(unit, aura))
            unit->CastSpell(unit, 54501, true);
    }

    void OnAuraRemove(Unit* unit, AuraApplication* application, AuraRemoveMode) override
    {
        if (application && ConsumesShadows(unit, application->GetBase()))
            unit->RemoveAurasDueToSpell(54501, unit->GetGUID());
    }
};
