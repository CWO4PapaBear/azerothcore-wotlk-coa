#ifndef AREA52_MARKED_FOR_DEATH_H
#define AREA52_MARKED_FOR_DEATH_H

#include "AscensionFreePick.h"
#include "Pet.h"
#include "Player.h"
#include "SpellAuraEffects.h"
#include "SpellInfo.h"

namespace Area52MarkedForDeath
{
constexpr uint32 Enchant = 953241;

inline bool Selected(AuraEffect const* effect, Unit* owner)
{
    return effect && effect->GetId() == Enchant && owner && AscensionFreePick::Applies(owner->ToPlayer());
}

inline bool Eligible(Unit const* actor, SpellInfo const* spell)
{
    if (!actor || !spell)
        return false;
    if (Player const* owner = actor->ToPlayer())
    {
        if (spell->IsAffected(SPELLFAMILY_HUNTER, flag96(0x00061800, 0x00800000, 0x00400001)))
            return true;
        for (uint32 original : {3044u, 2643u, 19503u, 19434u, 53209u, 954587u, 53351u})
            if (owner->MatchesSpellInteraction(spell->Id, original))
                return true;
        return false;
    }
    Unit const* owner = actor->GetOwner();
    return actor->IsPet() && owner && owner->ToPlayer() && owner->GetGuardianPet() == actor;
}
}

#endif
