#pragma once

#include "Area52MysticRealm.h"
#include "SpellAuraEffects.h"
#include "SpellMgr.h"
#include "Unit.h"

namespace Area52Dawnkeeper
{
inline bool HolyFireActive(Unit const* target)
{
    if (!target || !Area52MysticRealm::UsesFreePickEngine())
        return false;
    for (AuraEffect const* effect : target->GetAuraEffectsByType(SPELL_AURA_PERIODIC_DAMAGE))
        if (sSpellMgr->GetSpellTwinSource(effect->GetSpellInfo()->GetFirstRankSpell()->Id) == 14914)
            return true;
    return false;
}

inline float ModifiedAbsorbAmount(Unit const* target, SpellInfo const* spell, float amount)
{
    float const multiplier = target->GetTotalAuraMultiplier(
        SPELL_AURA_ASCENSION_MOD_ABSORB_AMOUNT_PCT, [spell](AuraEffect const* effect)
        {
            int32 const school = effect->GetMiscValue();
            if (school && !(uint32(school) & uint32(spell->GetSchoolMask())))
                return false;
            return !effect->HasSpellClassMask() || effect->IsAffectedOnSpell(spell);
        });
    amount *= multiplier;
    return amount * (HolyFireActive(target) ? 0.7f : 1.0f);
}

}
