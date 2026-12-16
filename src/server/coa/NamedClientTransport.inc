namespace Area52TrickClient
{
bool CatalogReady = false;

bool CostCatalogReady = false;
struct CostSource
{
    uint32 spell;
    uint8 effect;
    std::array<uint32, 2> rows;
    std::array<int32, 2> targets;
};
constexpr std::array<CostSource, 2> CostSources = {{
    {58923, EFFECT_1, {9223899, 9223900}, {760100, -33745}},
    {984311, EFFECT_0, {31168, 48654}, {760100, 2110100}}
}};

bool IsNamedCostSource(uint32 spell)
{
    return std::any_of(CostSources.begin(), CostSources.end(),
        [spell](auto const& source) { return source.spell == spell; });
}

bool CostBindingsValid()
{
    for (auto const& source : CostSources)
    {
        SpellInfo const* modifier = sSpellMgr->GetSpellInfo(source.spell);
        if (!modifier || !modifier->Effects[source.effect].IsAura(SPELL_AURA_ADD_PCT_MODIFIER) ||
            modifier->Effects[source.effect].MiscValue != SPELLMOD_COST)
            return false;
        std::set<std::pair<uint32, int32>> expected;
        for (uint32 i = 0; i < source.rows.size(); ++i)
            expected.emplace(source.rows[i], source.targets[i]);
        uint32 count = 0;
        for (SpellAffectEntry const* row : sSpellAffectStore)
            if (row->ModifierSpellID == source.spell)
            {
                if (!expected.erase({row->ID, row->AffectedSpellID}))
                    return false;
                ++count;
            }
        if (count != source.rows.size() || !expected.empty())
            return false;
        for (int32 target : source.targets)
        {
            std::set<uint32> visited;
            for (uint32 id = target < 0 ? uint32(-int64(target)) : uint32(target); id && visited.insert(id).second;
                id = target < 0 ? sSpellMgr->GetNextSpellInChain(id) : 0)
            {
                SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
                if (!info || info->SpellFamilyName != modifier->SpellFamilyName ||
                    (info->AttributesEx3 & 0x20000000u) ||
                    (info->SpellFamilyFlags & modifier->Effects[source.effect].SpellClassMask))
                    return false;
            }
            if (visited.size() != (target < 0 ? 10u : 1u))
                return false;
        }
    }
    return true;
}

bool SendNamedCost(Player* player, uint32 source, uint8 operation, int32 delta)
{
    if (!IsNamedCostSource(source) || operation != SPELLMOD_COST || !player || !player->GetSession() ||
        !player->IsInWorld() || player->GetSession()->PlayerLoading() ||
        !player->GetSession()->IsAscensionCompatEnabled())
        return false;
    if (!CostCatalogReady)
    {
        auto const& applied = player->GetSession()->GetTrickClientState().percentage.applied;
        auto const old = applied.find({source, operation});
        if (old == applied.end() || int64(delta) != -int64(old->second))
            return false;
    }
    WorldPacket modifier(SMSG_SET_PCT_SPELL_MODIFIER, 10);
    modifier << uint8(1) << uint8(operation) << int32(delta) << uint32(source);
    player->SendDirectMessage(&modifier);
    return true;
}

void AddNamedCosts(Player* player, Corrections& desired)
{
    if (!CostCatalogReady || !AscensionFreePick::Applies(player))
        return;
    for (auto const& source : CostSources)
    {
        Aura* aura = player->GetAura(source.spell, player->GetGUID());
        AuraApplication* application = aura ? aura->GetApplicationOfTarget(player->GetGUID()) : nullptr;
        AuraEffect* effect = aura ? aura->GetEffect(source.effect) : nullptr;
        if (aura && !aura->IsExpired() && application && application->HasEffect(source.effect) && effect)
            desired[{source.spell, SPELLMOD_COST}] = effect->GetAmount();
    }
}

bool ServerBindingsValid()
{
    for (auto const& binding : Bindings)
    {
        SpellInfo const* target = sSpellMgr->GetSpellInfo(binding.target);
        if (!binding.helper || !sSpellMgr->GetSpellInfo(binding.helper) || !target ||
            !target->SpellFamilyName || (target->AttributesEx3 & 0x20000000u)) return false;
        uint32 count = 0;
        for (SpellAffectEntry const* row : sSpellAffectStore)
            if (row->ModifierSpellID == binding.helper)
            {
                if (row->ID != binding.row || row->AffectedSpellID != int32(binding.target)) return false;
                ++count;
            }
        if (count != 1) return false;
    }
    return !Bindings.empty();
}

bool SendExact(Player* player, uint32 target, uint8 operation, int32 delta, bool flat)
{
    if (!player || !player->GetSession() || !player->IsInWorld() || player->GetSession()->PlayerLoading() ||
        !sSpellMgr->GetSpellInfo(target) || (operation != SPELLMOD_COST && operation != SPELLMOD_COOLDOWN))
        return false;
    auto binding = std::find_if(Bindings.begin(), Bindings.end(), [target](auto const& entry){return entry.target == target;});
    if (binding == Bindings.end()) return false;
    WorldPacket modifier(flat ? SMSG_SET_FLAT_SPELL_MODIFIER : SMSG_SET_PCT_SPELL_MODIFIER, 10);
    modifier << uint8(1) << uint8(operation) << int32(delta) << uint32(binding->helper);
    player->SendDirectMessage(&modifier);
    return true;
}

template<class OtherSum>
Corrections Desired(Player* player, OtherSum&& otherSum, bool flat)
{
    Corrections desired;
    if (!Area52TrickShots::Owns(player)) return desired;
    Aura* aura = player->GetAura(56453, player->GetGUID());
    if (!aura || aura->IsExpired() || !aura->GetCharges()) return desired;
    for (auto const& [id, entry] : player->GetSpellMap())
    {
        if (entry->State == PLAYERSPELL_REMOVED || !entry->Active || !entry->IsInSpec(player->GetActiveSpec())) continue;
        SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
        if (!info || info->IsPassive() || !Area52TrickShots::Multi(player, info) ||
            Area52TrickShots::Focused(player, info)) continue;
        if (std::none_of(Bindings.begin(), Bindings.end(), [id](auto const& entry){return entry.target == id;}))
            continue;
        for (uint8 op : {uint8(SPELLMOD_COST), uint8(SPELLMOD_COOLDOWN)})
        {
            int32 sum = otherSum(id, op);
            if (flat && sum == std::numeric_limits<int32>::min())
                throw std::overflow_error("flat correction out of range");
            desired[{id, op}] = flat ? -sum : ZeroPercentCorrection(sum);
        }
    }
    return desired;
}

void InitializeCatalog()
{
    CatalogReady = Area52MysticRealm::UsesFreePickEngine() && ServerBindingsValid();
    CostCatalogReady = Area52MysticRealm::UsesFreePickEngine() && CostBindingsValid();
}

bool Ready() { return CatalogReady; }

void Refresh(Player* player)
{
    if (!player || !player->GetSession() || !player->IsInWorld() || player->GetSession()->PlayerLoading() ||
        !player->GetSession()->IsAscensionCompatEnabled())
        return;
    SessionState& state = player->GetSession()->GetTrickClientState();
    if ((!CatalogReady && !CostCatalogReady && state.percentage.applied.empty() && state.flat.applied.empty()) ||
        state.reconciling) return;
    state.reconciling = true;
    struct Reset { bool& flag; ~Reset(){flag=false;} } reset{state.reconciling};
    Corrections flatDesired, pctDesired;
    try
    {
      for (bool flat : {true, false})
      {
        ModifierMirror& mirror = flat ? state.flatMirror : state.percentageMirror;
        Corrections desired;
        if (!state.closing && CatalogReady)
            desired = Desired(player, [&](uint32 id, uint8 operation)
            {
                SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
                return mirror.Sum(id, info->SpellFamilyName,
                    {info->SpellFamilyFlags[0], info->SpellFamilyFlags[1], info->SpellFamilyFlags[2]}, operation);
            }, flat);
        if (!flat && !state.closing) AddNamedCosts(player, desired);
        (flat ? flatDesired : pctDesired) = std::move(desired);
      }
    }
    catch (std::exception const&)
    {
        return;
    }
    for (bool flat : {true, false})
    {
        State& applied = flat ? state.flat : state.percentage;
        applied.Reconcile(flat ? flatDesired : pctDesired, [&](uint32 target, uint8 operation, int32 delta)
        {
            if (!flat && IsNamedCostSource(target)) return SendNamedCost(player, target, operation, delta);
            return SendExact(player, target, operation, delta, flat);
        });
    }
}

void ObserveFamily(Player const* player, uint16 opcode, uint8 bit,
    uint8 operation, int32 value, uint32 family)
{
    if (!player || !player->GetSession() || !player->GetSession()->IsAscensionCompatEnabled() ||
        bit >= 96 || (operation != SPELLMOD_COST && operation != SPELLMOD_COOLDOWN) ||
        (opcode != SMSG_SET_PCT_SPELL_MODIFIER && opcode != SMSG_SET_FLAT_SPELL_MODIFIER)) return;
    SessionState& state = player->GetSession()->GetTrickClientState();
    ModifierMirror& mirror = opcode == SMSG_SET_FLAT_SPELL_MODIFIER ? state.flatMirror : state.percentageMirror;
    mirror.SetFamilyPct(family, bit, operation, value);
    Refresh(const_cast<Player*>(player));
}

void AuraChanged(Unit* target, uint32 auraId)
{
    if (target && (auraId == 56453 || auraId == 979210 || IsNamedCostSource(auraId))) Refresh(target->ToPlayer());
}

void Closing(Player* player)
{
    if (!player || !player->GetSession()) return;
    player->GetSession()->GetTrickClientState().closing = true;
    Refresh(player);
}
}
