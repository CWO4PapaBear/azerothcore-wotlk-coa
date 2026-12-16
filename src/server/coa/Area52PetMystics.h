#ifndef AREA52_PET_MYSTICS_H
#define AREA52_PET_MYSTICS_H

#include <cstdint>

class Player;
class Unit;
class SpellInfo;
struct SpellModifier;

namespace Area52PetMystics
{
bool Ready();
bool Ready(std::uint32_t enchant);
bool RejectNarrowModifier(Player const* owner, SpellInfo const* spell, SpellModifier const* modifier,
    Unit const* castActor = nullptr);
float SpecialMultiplier(Unit const* actor, SpellInfo const* spell, bool periodic);
void Synchronize(Player* owner);
void Clear(Player* owner);
void Release(Player* owner, Unit* companion);
}

#endif
