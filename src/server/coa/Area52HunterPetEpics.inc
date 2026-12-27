#include "Area52KillCommandPair.h"
namespace Area52HunterEpics
{
constexpr uint32 Fetch = 979786;
constexpr uint32 Hunt = 84368;
constexpr uint32 HuntBuff = 84369;
constexpr uint32 Mend = 136;
constexpr uint32 HuntSource = 0xA520E201;

void FetchHit(Spell* spell, Unit* target, uint8 miss, uint32 damage)
{
    Player* owner = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
    if (!Active(owner, Fetch) || !owner->IsAlive() || spell->IsTriggered() || !target ||
        target == owner || miss != SPELL_MISS_NONE || !damage)
        return;
    for (uint32 origin : {3044u, 56641u, 2973u, 1495u, 19306u, 2974u})
        if (owner->MatchesSpellInteraction(spell->GetSpellInfo()->Id, origin))
        {
            owner->CastSpell(owner, 979787, true);
            return;
        }
}

bool MendTarget(Player* owner, Unit* target)
{
    return owner && target && target->IsAlive() && target->IsInWorld() &&
        ((owner->GetGuardianPet() == target && target->GetOwnerGUID() == owner->GetGUID()) ||
            (owner->GetCharm() == target && target->GetCharmerGUID() == owner->GetGUID()));
}

Aura* MendSource(Player* owner, Unit* target)
{
    if (!MendTarget(owner, target))
        return nullptr;
    for (auto const& entry : target->GetAppliedAuras())
    {
        Aura* aura = entry.second->GetBase();
        if (aura->GetCasterGUID() == owner->GetGUID() &&
            owner->MatchesSpellInteraction(aura->GetId(), Mend))
            return aura;
    }
    return nullptr;
}

void SyncHunt(Player* owner, Unit* target)
{
    if (!owner || !AscensionFreePick::Applies(owner) || !target)
        return;
    Aura* source = Active(owner, Hunt) ? MendSource(owner, target) : nullptr;
    Aura* buff = target->GetAura(HuntBuff, owner->GetGUID());
    if (!source)
    {
        if (buff && !AscensionMysticEnchant::HasIndependentGrant(owner, HuntBuff, Hunt))
            target->RemoveAurasDueToSpell(HuntBuff, owner->GetGUID());
        return;
    }
    if (buff && !buff->GetScriptValue(HuntSource) &&
        AscensionMysticEnchant::HasIndependentGrant(owner, HuntBuff, Hunt))
        return;
    if (!buff)
        buff = owner->AddAura(HuntBuff, target);
    if (!buff)
        return;
    buff->SetScriptValue(HuntSource, source->GetApplySequence());
    buff->SetMaxDuration(source->GetMaxDuration());
    buff->SetDuration(source->GetDuration());
}

void HuntApplied(Unit* target, Aura* aura)
{
    Player* owner = aura && aura->GetCaster() ? aura->GetCaster()->ToPlayer() : nullptr;
    if (owner && AscensionFreePick::Applies(owner) && owner->MatchesSpellInteraction(aura->GetId(), Mend))
        SyncHunt(owner, target);
}

void HuntRemoved(Unit* target, AuraApplication* application)
{
    Aura* source = application ? application->GetBase() : nullptr;
    if (!target || !source)
        return;
    if (source->GetId() == Hunt)
    {
        Player* owner = target->ToPlayer();
        if (owner && AscensionFreePick::Applies(owner))
        {
            if (AscensionMysticEnchant::HasIndependentGrant(owner, HuntBuff, Hunt))
                return;
            if (Unit* pet = owner->GetGuardianPet())
                if (Aura* buff = pet->GetAura(HuntBuff, owner->GetGUID()); buff && buff->GetScriptValue(HuntSource))
                    pet->RemoveAurasDueToSpell(HuntBuff, owner->GetGUID());
            if (Unit* charm = owner->GetCharm())
                if (Aura* buff = charm->GetAura(HuntBuff, owner->GetGUID()); buff && buff->GetScriptValue(HuntSource))
                    charm->RemoveAurasDueToSpell(HuntBuff, owner->GetGUID());
        }
        return;
    }
    Player* owner = source->GetCaster() ? source->GetCaster()->ToPlayer() : nullptr;
    if (owner && AscensionMysticEnchant::HasIndependentGrant(owner, HuntBuff, Hunt))
        return;
    if (Aura* buff = target->GetAura(HuntBuff, source->GetCasterGUID()); buff &&
        buff->GetScriptValue(HuntSource) == source->GetApplySequence())
        target->RemoveAurasDueToSpell(HuntBuff, source->GetCasterGUID());
}

void HuntUpdate(Unit* target)
{
    if (!target || !target->HasAura(HuntBuff))
        return;
    std::vector<ObjectGuid> removed;
    for (auto const& entry : target->GetAppliedAuras())
    {
        Aura* buff = entry.second->GetBase();
        if (buff->GetId() != HuntBuff)
            continue;
        Player* owner = buff->GetCaster() ? buff->GetCaster()->ToPlayer() : nullptr;
        if (!owner)
        {
            if (buff->GetScriptValue(HuntSource))
                removed.push_back(buff->GetCasterGUID());
            continue;
        }
        if (!AscensionFreePick::Applies(owner))
            continue;
        if (AscensionMysticEnchant::HasIndependentGrant(owner, HuntBuff, Hunt))
        {
            buff->SetScriptValue(HuntSource, 0);
            continue;
        }
        Aura* source = Active(owner, Hunt) ? MendSource(owner, target) : nullptr;
        if (!source || source->GetApplySequence() != buff->GetScriptValue(HuntSource))
            removed.push_back(buff->GetCasterGUID());
    }
    for (ObjectGuid caster : removed)
        target->RemoveAurasDueToSpell(HuntBuff, caster);
}

void ConfigurePet(SpellInfo* info)
{
    if (!info || !Area52MysticRealm::UsesFreePickEngine())
        return;
    if (info->Id == Fetch || info->Id == Hunt)
    {
        info->ProcFlags = 0;
        uint8 const slot = info->Id == Fetch ? 1 : 0;
        info->Effects[slot].ApplyAuraName = SPELL_AURA_DUMMY;
        info->Effects[slot].TriggerSpell = 0;
    }
}

bool PetReady(uint32 id)
{
    SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
    if (!info || info->ProcFlags)
        return false;
    if (id == Fetch)
        return info->Effects[EFFECT_0].IsAura(SPELL_AURA_ADD_FLAT_MODIFIER) &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_DUMMY) && sSpellMgr->GetSpellInfo(979787) &&
            sSpellMgr->GetSpellInfo(34026) && sSpellMgr->GetSpellInfo(34027) && sSpellMgr->GetSpellInfo(58914);
    if (id == Hunt)
        return info->Effects[EFFECT_0].IsAura(SPELL_AURA_DUMMY) &&
            info->Effects[EFFECT_1].IsAura(SPELL_AURA_ADD_PCT_MODIFIER) && sSpellMgr->GetSpellInfo(Mend) &&
            sSpellMgr->GetSpellInfo(HuntBuff);
    return false;
}
}

class area52_hunter_pet_epics : public UnitScript
{
public:
    area52_hunter_pet_epics() : UnitScript("area52_hunter_pet_epics", true,
        {UNITHOOK_ON_AURA_APPLY, UNITHOOK_ON_AURA_REMOVE, UNITHOOK_ON_UNIT_UPDATE}) { }
    void OnAuraApply(Unit* target, Aura* aura) override { Area52HunterEpics::HuntApplied(target, aura); }
    void OnAuraRemove(Unit* target, AuraApplication* application, AuraRemoveMode) override
    {
        if (application)
            Area52KillCommandPair::Removed(target, application->GetBase());
        Area52HunterEpics::HuntRemoved(target, application);
    }
    void OnUnitUpdate(Unit* target, uint32) override { Area52HunterEpics::HuntUpdate(target); }
};
