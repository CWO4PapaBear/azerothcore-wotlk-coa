namespace Area52HunterEpics
{
constexpr uint32 Beast = 983035;
constexpr uint32 BeastShot = 983036;
constexpr uint32 BeastBleed = 983037;
bool BeastCallbacksRegistered = false;

struct BeastCooldown : DataMap::Base
{
    Milliseconds ReadyAt{0};
};

bool BeastPeriodicPermission(AuraEffect const* effect, SpellInfo const* info)
{
    if (!effect || !info || effect->GetId() != Beast || effect->GetEffIndex() != EFFECT_2 ||
        effect->GetBase()->GetType() != UNIT_AURA_TYPE)
        return false;
    Player* owner = effect->GetBase()->GetUnitOwner()->ToPlayer();
    return Active(owner, Beast) && effect->GetCasterGUID() == owner->GetGUID() &&
        owner->MatchesSpellInteraction(info->Id, BeastBleed);
}

void BeastHit(Spell* spell, Unit* target, uint8 miss, uint32 damage, bool critical)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Active(owner, Beast) || !owner->IsAlive() || !target || target == owner ||
        miss != SPELL_MISS_NONE || !damage || !critical || spell->GetTriggeredByAuraSpellInfo() ||
        !HunterAbility(owner, spell->GetSpellInfo()) || !target->HasAura(BeastBleed, owner->GetGUID()))
        return;
    BeastCooldown* cooldown = owner->CustomData.GetDefault<BeastCooldown>("Area52BeastShotCooldown");
    Milliseconds const now = GameTime::GetGameTimeMS();
    if (now < cooldown->ReadyAt)
        return;
    cooldown->ReadyAt = now + Milliseconds(1000);
    constexpr std::array<uint32, 3> choices = {983038, 983039, 983040};
    owner->CastSpell(owner, choices[urand(0, 2)], true);
}

void ConfigureBeast(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine() || info->Id != Beast)
        return;
    info->ProcFlags = 0;
    info->ProcCharges = 0;
    info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
    info->Effects[EFFECT_1].TriggerSpell = 0;
}

bool BeastReady()
{
    if (!BeastCallbacksRegistered)
        return false;
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Beast);
    SpellInfo const* shot = sSpellMgr->GetSpellInfo(BeastShot);
    SpellInfo const* bleed = sSpellMgr->GetSpellInfo(BeastBleed);
    if (!root || root->ProcFlags || root->ProcCharges ||
        !root->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) || root->Effects[EFFECT_1].TriggerSpell ||
        !root->Effects[EFFECT_2].IsAura(SPELL_AURA_ABILITY_PERIODIC_CRIT) ||
        !shot || shot->Effects[EFFECT_0].Effect != SPELL_EFFECT_NORMALIZED_WEAPON_DMG ||
        shot->Effects[EFFECT_1].Effect != SPELL_EFFECT_TRIGGER_SPELL ||
        shot->Effects[EFFECT_1].TriggerSpell != BeastBleed ||
        shot->Effects[EFFECT_2].Effect != SPELL_EFFECT_WEAPON_PERCENT_DAMAGE ||
        !bleed || !bleed->Effects[EFFECT_1].IsAura(SPELL_AURA_PERIODIC_DAMAGE) ||
        bleed->Effects[EFFECT_1].Amplitude != 3000 || bleed->GetDuration() != 12000 ||
        !sSpellMgr->GetSpellInfo(19801))
        return false;
    constexpr std::array<uint32, 3> helpers = {983038, 983039, 983040};
    constexpr std::array<uint32, 3> targets = {19574, 954587, 34026};
    constexpr std::array<int32, 3> reductions = {-7000, -3000, -3000};
    for (std::size_t i = 0; i < helpers.size(); ++i)
    {
        SpellInfo const* helper = sSpellMgr->GetSpellInfo(helpers[i]);
        if (!helper || helper->Effects[EFFECT_0].Effect != SPELL_EFFECT_ASCENSION_MODIFY_COOLDOWN ||
            helper->Effects[EFFECT_0].MiscValue != int32(targets[i]) ||
            helper->Effects[EFFECT_0].CalcValue() != reductions[i] || !sSpellMgr->GetSpellInfo(targets[i]))
            return false;
    }
    auto const& grants = AscensionMysticEnchant::SpellGrants;
    return std::any_of(grants.begin(), grants.end(), [](auto const& grant)
    {
        return grant.Enchant == Beast && grant.Spell == BeastShot && grant.Requires == 19801 && !grant.Replaces;
    });
}
}
