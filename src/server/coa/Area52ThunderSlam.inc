namespace Area52ThunderSlam
{
constexpr uint32 Enchant = 978236;
constexpr uint32 Charges = 978822;
constexpr uint32 Assault = 978816;
constexpr uint32 Overloaded = 978821;
constexpr uint32 Blade = 978823;
constexpr uint32 BladeDamage = 978840;
constexpr uint32 Vulnerability = 909012;
constexpr uint32 Veins = 983771;
constexpr std::array<uint32, 8> SlamRanks = {978826, 978992, 978993, 978994, 978995, 978996, 978997, 978998};

bool Slam(uint32 id)
{
    return std::find(SlamRanks.begin(), SlamRanks.end(), id) != SlamRanks.end();
}

constexpr std::array<uint32, 8> BladeRanks = {978823, 979073, 979074, 979075, 979076, 979077, 979078, 979079};
constexpr std::array<uint32, 8> BladeDamageRanks = {978840, 979913, 979914, 979915, 979916, 979917, 979918, 979919};

bool IsBlade(uint32 id)
{
    return std::find(BladeRanks.begin(), BladeRanks.end(), id) != BladeRanks.end();
}

bool IsBladeDamage(uint32 id)
{
    return std::find(BladeDamageRanks.begin(), BladeDamageRanks.end(), id) != BladeDamageRanks.end();
}

bool WeaponReady(Player* player)
{
    Item* main = player ? player->GetWeaponForAttack(BASE_ATTACK, true) : nullptr;
    return main && main->GetTemplate()->InventoryType == INVTYPE_2HWEAPON &&
        !player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_OFFHAND);
}

bool Active(Player* player)
{
    return player && AscensionFreePick::Applies(player) && player->HasAura(Enchant) &&
        AscensionMysticEnchant::GrantsActive(player, Enchant) && WeaponReady(player);
}

bool Matches(Player* player, SpellInfo const* info, uint32 original)
{
    return player && info && player->MatchesSpellInteraction(info->Id, original);
}

void Synchronize(Player* player)
{
    if (!player || !AscensionFreePick::Applies(player) || !player->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(player))
        return;
    if (Active(player))
    {
        if (!player->HasAura(Overloaded))
            player->CastSpell(player, Overloaded, true);
    }
    else
        for (uint32 helper : {Charges, Assault, Overloaded, Veins})
            if (!AscensionMysticEnchant::HasIndependentGrant(player, helper, Enchant))
                player->RemoveAurasDueToSpell(helper, player->GetGUID());
}

void Scale(TargetInfo& hit, float factor)
{
    hit.damage = int32(float(hit.damage) * factor);
    hit.damageBeforeTakenMods = int32(float(hit.damageBeforeTakenMods) * factor);
    hit.area52AgilityCriticalDamage *= factor;
}
}

class area52_thunder_slam_casts : public AllSpellScript
{
public:
    area52_thunder_slam_casts() : AllSpellScript("area52_thunder_slam_casts",
        {ALLSPELLHOOK_ON_SPELL_CHECK_CAST, ALLSPELLHOOK_ON_BEFORE_EFFECTS,
            ALLSPELLHOOK_ON_CALCULATED_TARGET, ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellCheckCast(Spell* spell, bool, SpellCastResult& result) override
    {
        using namespace Area52ThunderSlam;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) ||
            (!Slam(spell->GetSpellInfo()->Id) && !IsBlade(spell->GetSpellInfo()->Id)))
            return;
        if (!Active(player))
            result = SPELL_FAILED_EQUIPPED_ITEM_CLASS;
        else if (!player->HasAura(Charges))
            result = SPELL_FAILED_CASTER_AURASTATE;
    }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        using namespace Area52ThunderSlam;
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || !info || !Active(player) || spell->IsTriggered() || spell->GetScriptValue(Enchant))
            return;
        spell->SetScriptValue(Enchant, 1);
        if (Matches(player, info, 403) || Matches(player, info, 421))
        {
            if (player->HasAura(Assault))
            {
                spell->SetScriptValue(Assault, 1);
                player->RemoveAurasDueToSpell(Assault, player->GetGUID());
            }
            player->CastSpell(player, Charges, true);
        }
        if (Slam(info->Id) || IsBlade(info->Id))
        {
            if (Aura* charges = player->GetAura(Charges, player->GetGUID()))
                charges->ModStackAmount(-1);
            for (auto const& [rank, state] : player->GetSpellMap())
                if (player->MatchesSpellInteraction(rank, 6343))
                    player->ModifySpellCooldown(rank, -2000);
        }
    }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& hit) override
    {
        using namespace Area52ThunderSlam;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!target || !Active(player) || hit.damage <= 0)
            return;
        SpellInfo const* info = spell->GetSpellInfo();
        bool const pvp = target->IsCharmedOwnedByPlayerOrPlayer();
        if (Matches(player, info, 6343))
        {
            if (pvp)
                Scale(hit, 0.55f);
            if (target->HasAura(Vulnerability, player->GetGUID()))
                Scale(hit, pvp ? 2.5f : 3.0f);
        }
        if (!pvp && spell->GetScriptValue(Assault) && Matches(player, info, 403))
            Scale(hit, 2.2f);
        if (IsBladeDamage(info->Id))
            if (Aura* veins = player->GetAura(Veins, player->GetGUID()))
                Scale(hit, 1.0f + 0.12f * veins->GetStackAmount());
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        using namespace Area52ThunderSlam;
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!target || !Active(player) || miss != SPELL_MISS_NONE || !damage)
            return;
        SpellInfo const* info = spell->GetSpellInfo();
        if (IsBladeDamage(info->Id) && !spell->GetScriptValue(Veins))
        {
            spell->SetScriptValue(Veins, 1);
            player->CastSpell(target, Vulnerability, true);
            player->CastSpell(player, Veins, true);
        }
        if ((Matches(player, info, 6343) || Matches(player, info, 5308) || info->Id == 20647) &&
            !spell->GetScriptValue(Assault))
        {
            spell->SetScriptValue(Assault, 1);
            player->CastSpell(player, Assault, true);
        }
    }
};

class area52_thunder_slam_metadata : public GlobalScript
{
public:
    area52_thunder_slam_metadata() : GlobalScript("area52_thunder_slam_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        using namespace Area52ThunderSlam;
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        if (info->Id == Enchant)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_0].TriggerSpell = 0;
        }
        if (info->Id == Charges)
            info->StackAmount = 4;
        if (info->Id == Assault)
        {
            info->ProcCharges = 0;
            info->Effects[EFFECT_1].Effect = 0;
            info->Effects[EFFECT_2].Effect = 0;
        }
        if (Slam(info->Id))
        {
            info->MaxAffectedTargets = 5;
            info->Effects[EFFECT_1].Effect = SPELL_EFFECT_WEAPON_PERCENT_DAMAGE;
        }
        if (IsBlade(info->Id))
        {
            info->Effects[EFFECT_0].Effect = 0;
            info->Effects[EFFECT_2].Effect = 0;
        }
        if (info->Id == Vulnerability)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_1].Effect = 0;
        }
        if (info->Id == Veins)
        {
            info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
            info->ProcCharges = 0;
            info->StackAmount = 5;
        }
        if (info->Id == Overloaded)
        {
            info->Effects[EFFECT_0].Effect = 0;
            info->Effects[EFFECT_1].Effect = 0;
            info->Effects[EFFECT_2].ApplyAuraName = SPELL_AURA_OVERRIDE_CLASS_SCRIPTS;
            info->Effects[EFFECT_2].MiscValue = ASCENSION_SPELL_POWER_COEFFICIENT_FLAT;
        }
    }
};

bool HasArea52ThunderSlamHandlers()
{
    using namespace Area52ThunderSlam;
    for (uint32 id : {Enchant, Charges, Assault, Overloaded, Blade, BladeDamage, Vulnerability, Veins})
        if (!sSpellMgr->GetSpellInfo(id))
            return false;
    for (uint32 id : SlamRanks)
    {
        SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
        SpellBonusEntry const* bonus = sSpellMgr->GetSpellBonusData(id);
        if (!info || info->MaxAffectedTargets != 5 || !bonus ||
            std::abs(bonus->direct_damage - 0.15f) > 0.000001f ||
            std::abs(bonus->ap_bonus - 0.15f) > 0.000001f)
            return false;
    }
    for (uint32 id : BladeRanks)
    {
        SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
        if (!info || info->Effects[EFFECT_0].Effect || info->Effects[EFFECT_2].Effect)
            return false;
    }
    for (uint32 id : BladeDamageRanks)
    {
        SpellBonusEntry const* bonus = sSpellMgr->GetSpellBonusData(id);
        if (!sSpellMgr->GetSpellInfo(id) || !bonus ||
            std::abs(bonus->direct_damage - 0.13f) > 0.000001f ||
            std::abs(bonus->ap_bonus - 0.13f) > 0.000001f)
            return false;
    }
    SpellBonusEntry const* blade = sSpellMgr->GetSpellBonusData(BladeDamage);
    return blade && std::abs(blade->direct_damage - 0.13f) < 0.000001f &&
        std::abs(blade->ap_bonus - 0.13f) < 0.000001f &&
        sSpellMgr->GetSpellInfo(Charges)->StackAmount == 4 &&
        sSpellMgr->GetSpellInfo(Veins)->ProcCharges == 0 &&
        sSpellMgr->GetSpellInfo(Overloaded)->Effects[EFFECT_2].MiscValue ==
            ASCENSION_SPELL_POWER_COEFFICIENT_FLAT;
}
