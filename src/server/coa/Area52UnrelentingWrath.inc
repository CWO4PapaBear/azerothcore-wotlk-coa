namespace Area52WrathPetEffects
{
bool Activate(Player* player);
void Clear(Player* player);
}

namespace Area52BeastCleave
{
void RemoveLegendaryState(Player* player);
}

namespace Area52UnrelentingWrath
{
constexpr uint32 Enchant = 965288;
constexpr uint32 Assault = 983870;
constexpr uint32 RetiredCharge = 983873;
constexpr uint32 Effectiveness = 983872;
constexpr uint32 CastCounted = 0xA520A001;

bool Active(Player* player)
{
    return player && AscensionFreePick::Applies(player) &&
        player->HasAura(Enchant, player->GetGUID()) && AscensionMysticEnchant::GrantsActive(player, Enchant);
}

bool NativeHunterShot(SpellInfo const* info)
{
    if (!info || info->SpellFamilyName != SPELLFAMILY_HUNTER || info->IsAutoRepeatRangedSpell() || info->IsPassive() ||
        sSpellMgr->GetFirstSpellInChain(info->Id) == 3045)
        return false;
    if (SpellInfo const* rapid = sSpellMgr->GetSpellInfo(3045))
        if (info->DmgClass == SPELL_DAMAGE_CLASS_RANGED &&
            (info->SpellFamilyFlags & rapid->Effects[EFFECT_1].SpellClassMask))
            return true;
    switch (sSpellMgr->GetFirstSpellInChain(info->Id))
    {
        case 1510:
        case 1978:
        case 3034:
        case 3043:
        case 3674:
        case 5116:
        case 19801:
        case 20736:
        case 954587:
            return true;
        default:
            return false;
    }
}

bool HunterShot(Player* player, SpellInfo const* info)
{
    if (!player || !info || info->IsAutoRepeatRangedSpell() || info->IsPassive())
        return false;
    if (NativeHunterShot(info))
        return true;
    for (uint32 origin : player->GetSpellInteractionOrigins(info->Id))
        if (NativeHunterShot(sSpellMgr->GetSpellInfo(origin)))
            return true;
    return false;
}

void OnCast(Spell* spell, Player* player, SpellInfo const* info)
{
    if (!spell || !Active(player) || !player->IsAlive() || !player->IsInWorld() || spell->IsTriggered() ||
        spell->GetScriptValue(CastCounted) || !HunterShot(player, info))
        return;
    SpellInfo const* assaultInfo = sSpellMgr->GetSpellInfo(Assault);
    if (!assaultInfo || !assaultInfo->StackAmount || assaultInfo->StackAmount > 255)
        return;
    spell->SetScriptValue(CastCounted, 1);
    Aura* assault = player->GetAura(Assault, player->GetGUID());
    uint32 const stacks = assault ? assault->GetStackAmount() : 0;
    if (!assault)
        assault = player->AddAura(Assault, player);
    if (!assault)
        return;
    uint32 const next = std::min<uint32>(stacks + 1, assaultInfo->StackAmount);
    assault->SetStackAmount(uint8(next));
    assault->SetMaxDuration(-1);
    assault->SetDuration(-1);
    if (next == assaultInfo->StackAmount && Area52WrathPetEffects::Activate(player))
        player->RemoveAurasDueToSpell(Assault, player->GetGUID());
}

void Synchronize(Player* player)
{
    if (!player || !AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player))
        return;
    player->RemoveAurasDueToSpell(RetiredCharge, player->GetGUID());
    if (!Active(player))
    {
        player->RemoveAurasDueToSpell(Assault, player->GetGUID());
        if (!AscensionMysticEnchant::HasIndependentGrant(player, Effectiveness, Enchant))
            player->RemoveAurasDueToSpell(Effectiveness, player->GetGUID());
        Area52WrathPetEffects::Clear(player);
        Area52BeastCleave::RemoveLegendaryState(player);
        return;
    }
    if (!player->HasAura(Effectiveness, player->GetGUID()))
        player->AddAura(Effectiveness, player);
    if (Aura* assault = player->GetAura(Assault, player->GetGUID()))
    {
        SpellInfo const* info = sSpellMgr->GetSpellInfo(Assault);
        if (!info || !info->StackAmount || info->StackAmount > 255)
        {
            player->RemoveAurasDueToSpell(Assault, player->GetGUID());
            return;
        }
        if (assault->GetStackAmount() > info->StackAmount)
            assault->SetStackAmount(uint8(info->StackAmount));
        assault->SetMaxDuration(-1);
        assault->SetDuration(-1);
    }
}

void Configure(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine())
        return;
    if (info->Id == Assault)
        info->DurationEntry = sSpellDurationStore.LookupEntry(21);
    if (info->Id == Effectiveness)
    {
        info->ProcFlags = 0;
        info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
        info->Effects[EFFECT_1].TriggerSpell = 0;
    }
}

bool Ready()
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Enchant);
    SpellInfo const* assault = sSpellMgr->GetSpellInfo(Assault);
    SpellInfo const* wrath = sSpellMgr->GetSpellInfo(965289);
    SpellInfo const* modifier = sSpellMgr->GetSpellInfo(Effectiveness);
    SpellInfo const* rapid = sSpellMgr->GetSpellInfo(3045);
    return root && root->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) && rapid &&
        bool(rapid->Effects[EFFECT_1].SpellClassMask) &&
        assault && assault->StackAmount == 10 && assault->DurationEntry &&
        assault->DurationEntry->Duration[0] == -1 && assault->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
        wrath && !wrath->CasterAuraSpell && modifier && !modifier->ProcFlags &&
        modifier->Effects[EFFECT_0].IsAura(SPELL_AURA_ADD_FLAT_MODIFIER) &&
        modifier->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) &&
        modifier->Effects[EFFECT_2].IsAura(SPELL_AURA_ADD_PCT_MODIFIER);
}
}

class area52_unrelenting_wrath_casts : public AllSpellScript
{
public:
    area52_unrelenting_wrath_casts() : AllSpellScript("area52_unrelenting_wrath_casts",
        {ALLSPELLHOOK_ON_CAST}) { }

    void OnSpellCast(Spell* spell, Unit* caster, SpellInfo const* info, bool) override
    {
        Area52UnrelentingWrath::OnCast(spell, caster ? caster->ToPlayer() : nullptr, info);
    }
};

class area52_unrelenting_wrath_lifecycle : public UnitScript
{
public:
    area52_unrelenting_wrath_lifecycle() : UnitScript("area52_unrelenting_wrath_lifecycle", true,
        {UNITHOOK_ON_AURA_REMOVE}) { }

    void OnAuraRemove(Unit* unit, AuraApplication* application, AuraRemoveMode) override
    {
        using namespace Area52UnrelentingWrath;
        Player* player = unit ? unit->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) || !application ||
            application->GetBase()->GetId() != Enchant ||
            application->GetBase()->GetCasterGUID() != player->GetGUID())
            return;
        player->RemoveAurasDueToSpell(Assault, player->GetGUID());
        player->RemoveAurasDueToSpell(RetiredCharge, player->GetGUID());
        if (!AscensionMysticEnchant::HasIndependentGrant(player, Effectiveness, Enchant))
            player->RemoveAurasDueToSpell(Effectiveness, player->GetGUID());
        Area52WrathPetEffects::Clear(player);
        Area52BeastCleave::RemoveLegendaryState(player);
    }
};

class area52_unrelenting_wrath_metadata : public GlobalScript
{
public:
    area52_unrelenting_wrath_metadata() : GlobalScript("area52_unrelenting_wrath_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        Area52UnrelentingWrath::Configure(info);
    }
};
