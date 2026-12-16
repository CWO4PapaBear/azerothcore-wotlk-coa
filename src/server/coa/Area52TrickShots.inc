#include "Area52TrickShots.h"
#include <algorithm>
#include <array>

namespace Area52TrickShots
{
constexpr uint32 Root = 979210;
constexpr uint32 Readiness = 979211;
constexpr uint32 LockAndLoad = 56453;
constexpr uint32 Captured = 979210001;
constexpr uint32 Sequence = 979210002;
constexpr uint32 Consumed = 979210003;
constexpr uint32 HitCount = 979210004;
constexpr uint32 FirstHit = 979210005;
constexpr uint32 Granted = 979210008;
constexpr uint32 AmmoTaken = 979210009;

constexpr std::array<uint32, 46> FocusedIds = {284077, 284079, 284081, 284083, 284084, 286068, 286069, 286070, 286071, 286072, 286073, 286074, 286075, 286076, 286077, 286078, 286079, 286080, 286081, 286082, 286083, 286084, 286085, 882643, 882644, 882645, 882646, 882647, 882648, 882649, 978758, 978761, 978762, 978769, 978787, 978788, 978789, 978790, 978791, 978792, 978793, 978794, 978795, 978796, 978797, 978798};
constexpr std::array<uint32, 46> ExcludedShots = {274594, 274601, 274602, 274603, 274604, 274605, 274606, 274607, 274608, 284517, 284520, 284521, 284522, 284523, 284524, 284525, 284526, 284527, 904720, 904721, 904722, 904723, 904724, 904725, 904726, 904727, 904728, 978624, 978862, 978863, 978864, 978865, 978866, 978867, 978868, 978869, 978870, 982377, 982378, 982379, 982380, 982381, 982382, 982383, 982384, 982385};

template<std::size_t N>
bool InFamily(Player const* owner, SpellInfo const* info, std::array<uint32, N> const& ids)
{
    if (!owner || !info)
        return false;
    if (std::find(ids.begin(), ids.end(), info->Id) != ids.end())
        return true;
    for (uint32 origin : owner->GetSpellInteractionOrigins(info->Id))
        if (std::find(ids.begin(), ids.end(), origin) != ids.end())
            return true;
    return false;
}

bool Owns(Player const* owner)
{
    return owner && AscensionFreePick::Applies(owner) && owner->IsInWorld() &&
        AscensionMysticEnchant::CollectionLoaded(const_cast<Player*>(owner)) &&
        owner->HasAura(Root, owner->GetGUID()) && AscensionMysticEnchant::GrantsActive(owner, Root);
}

bool Focused(Player const* owner, SpellInfo const* info)
{
    return InFamily(owner, info, FocusedIds);
}

bool Multi(Player const* owner, SpellInfo const* info)
{
    return owner && info && owner->MatchesSpellInteraction(info->Id, 2643);
}

bool Eligible(Player const* owner, SpellInfo const* info)
{
    return Owns(owner) && info && !info->IsPassive() && !info->IsAutoRepeatRangedSpell() &&
        !InFamily(owner, info, ExcludedShots) &&
        (owner->MatchesSpellInteraction(info->Id, 19434) || owner->MatchesSpellInteraction(info->Id, 3044));
}

bool Empowered(Spell const* spell)
{
    return spell && !spell->IsTriggered() && spell->GetScriptValue(Sequence);
}

void Capture(Spell* spell)
{
    if (!spell || spell->GetScriptValue(Captured))
        return;
    spell->SetScriptValue(Captured, 1);
    Player* owner = spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (spell->IsTriggered() || !Eligible(owner, spell->GetSpellInfo()))
        return;
    if (Aura* ready = owner->GetAura(Readiness, owner->GetGUID()); ready && !ready->IsExpired())
        spell->SetScriptValue(Sequence, ready->GetApplySequence());
}

void ChainTargets(Spell* spell, uint32& count)
{
    Capture(spell);
    if (Empowered(spell))
        count = 6;
}

bool UsesLockAndLoad(Spell* spell)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Owns(owner) || spell->IsTriggered() || !Multi(owner, spell->GetSpellInfo()) ||
        Focused(owner, spell->GetSpellInfo()))
        return false;
    Aura* buff = owner->GetAura(LockAndLoad, owner->GetGUID());
    return buff && !buff->IsExpired() &&
        (buff->GetCharges() || spell->m_appliedMods.contains(buff));
}

bool SkipAmmo(Spell* spell)
{
    if (UsesLockAndLoad(spell))
        return true;
    if (!Empowered(spell))
        return false;
    if (spell->GetScriptValue(AmmoTaken))
        return true;
    spell->SetScriptValue(AmmoTaken, 1);
    return false;
}

void BeforeEffects(Spell* spell)
{
    if (!spell || !spell->GetCaster())
        return;
    Player* owner = spell->GetCaster()->ToPlayer();
    if (!owner)
        return;
    if (UsesLockAndLoad(spell))
        spell->m_appliedMods.insert(owner->GetAura(LockAndLoad, owner->GetGUID()));
    if (!Empowered(spell) || spell->GetScriptValue(Consumed))
        return;
    spell->SetScriptValue(Consumed, 1);
    if (Aura* ready = owner->GetAura(Readiness, owner->GetGUID()); ready &&
        ready->GetApplySequence() == spell->GetScriptValue(Sequence))
        owner->RemoveAurasDueToSpell(Readiness, owner->GetGUID());
}

void Hit(Spell* spell, Unit* target, uint8 miss)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Owns(owner) || spell->IsTriggered() || spell->GetScriptValue(Granted) ||
        !Multi(owner, spell->GetSpellInfo()) || !target || miss != SPELL_MISS_NONE ||
        (target == owner || owner->IsFriendlyTo(target)))
        return;
    uint64 const guid = target->GetGUID().GetRawValue();
    uint32 const count = uint32(spell->GetScriptValue(HitCount));
    for (uint32 index = 0; index < count; ++index)
        if (spell->GetScriptValue(FirstHit + index) == guid)
            return;
    if (count >= 3)
        return;
    spell->SetScriptValue(FirstHit + count, guid);
    spell->SetScriptValue(HitCount, count + 1);
    if (count == 2)
    {
        spell->SetScriptValue(Granted, 1);
        owner->CastSpell(owner, Readiness, true);
    }
}

void Damage(Spell* spell, Unit* target, TargetInfo& hit)
{
    if (!Empowered(spell) || !target || target->GetCharmerOrOwnerPlayerOrPlayerItself() || hit.damage <= 0)
        return;
    AddPct(hit.damage, 25);
    AddPct(hit.damageBeforeTakenMods, 25);
    AddPct(hit.area52AgilityCriticalDamage, 25);
}

void Synchronize(Player* owner)
{
    Area52TrickClient::Refresh(owner);

    if (!owner || !AscensionFreePick::Applies(owner) || !owner->IsInWorld() ||
        !AscensionMysticEnchant::CollectionLoaded(owner) || Owns(owner))
        return;
    for (uint32 helper : {Readiness, 979212u, 979209u})
        if (!AscensionMysticEnchant::HasIndependentGrant(owner, helper, Root))
            owner->RemoveAurasDueToSpell(helper, owner->GetGUID());
}

void Configure(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine())
        return;
    if (info->Id == Root || info->Id == Readiness || info->Id == 979212 || info->Id == 979209)
    {
        info->ProcFlags = 0;
        info->ProcCharges = 0;
        for (auto& effect : info->Effects)
            if (effect.IsAura())
            {
                effect.ApplyAuraName = SPELL_AURA_DUMMY;
                effect.TriggerSpell = 0;
            }
    }
}

void RefreshMetadata()
{
    for (uint32 id : {Root, Readiness, 979212u, 979209u})
        Configure(const_cast<SpellInfo*>(sSpellMgr->GetSpellInfo(id)));
}

bool Registered()
{
    for (uint16 hook : {ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_HIT_RESULT,
        ALLSPELLHOOK_ON_CALCULATED_TARGET})
    {
        auto const& hooks = ScriptRegistry<AllSpellScript>::EnabledHooks;
        if (hook >= hooks.size() || std::none_of(hooks[hook].begin(), hooks[hook].end(),
            [](AllSpellScript const* script)
            {
                return script && script->GetName() == "area52_trick_shots_casts";
            }))
            return false;
    }
    auto const& hooks = ScriptRegistry<GlobalScript>::EnabledHooks;
    return GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR < hooks.size() &&
        std::any_of(hooks[GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR].begin(),
            hooks[GLOBALHOOK_ON_LOAD_SPELL_CUSTOM_ATTR].end(), [](GlobalScript const* script)
            {
                return script && script->GetName() == "area52_trick_shots_metadata";
            });
}

bool Ready()
{
    SpellInfo const* root = sSpellMgr->GetSpellInfo(Root);
    SpellInfo const* ready = sSpellMgr->GetSpellInfo(Readiness);
    return Area52TrickClient::Ready() && Registered() && root && ready && !root->ProcFlags && !ready->ProcFlags && !ready->ProcCharges &&
        root->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
        ready->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
        ready->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) && ready->GetDuration() == 8000 &&
        sSpellMgr->GetSpellInfo(2643) && sSpellMgr->GetSpellInfo(19434) && sSpellMgr->GetSpellInfo(3044) &&
        sSpellMgr->GetSpellInfo(LockAndLoad);
}
}

class area52_trick_shots_casts : public AllSpellScript
{
public:
    area52_trick_shots_casts() : AllSpellScript("area52_trick_shots_casts",
        {ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_HIT_RESULT, ALLSPELLHOOK_ON_CALCULATED_TARGET}) { }
    void OnSpellBeforeEffects(Spell* spell, Unit*, SpellInfo const*) override
    {
        Area52TrickShots::BeforeEffects(spell);
    }
    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32, uint32, bool) override
    {
        Area52TrickShots::Hit(spell, target, miss);
    }
    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& hit) override
    {
        Area52TrickShots::Damage(spell, target, hit);
    }
};

class area52_trick_shots_metadata : public GlobalScript
{
public:
    area52_trick_shots_metadata() : GlobalScript("area52_trick_shots_metadata") { }
    void OnLoadSpellCustomAttr(SpellInfo* info) override { Area52TrickShots::Configure(info); }
};
