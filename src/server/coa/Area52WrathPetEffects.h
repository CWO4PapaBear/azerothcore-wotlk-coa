#ifndef AREA52_WRATH_PET_EFFECTS_H
#define AREA52_WRATH_PET_EFFECTS_H

class Aura;
class AuraEffect;
class Player;
class SpellInfo;
class Unit;

namespace Area52WrathPetEffects
{
bool IsTransientGrant(Aura const* aura);
void OnDurationChange(Aura* aura);
bool HandleRage(Aura* source, Unit* pet, bool apply, bool onReapply);
bool Activate(Player* player);
void Clear(Player* player);
bool IsOwnedArea52Pet(Unit const* pet);
float SpecialDamageMultiplier(Unit const* pet, SpellInfo const* spell);
bool BloodshedAffectsSpell(AuraEffect const* effect, SpellInfo const* spell);
float BloodshedSwingMultiplier(Unit const* target, Unit const* pet, SpellInfo const* spell);
}

#endif
