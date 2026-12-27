#ifndef AREA52_GAP_CLOSER_COOLDOWNS_H
#define AREA52_GAP_CLOSER_COOLDOWNS_H

#include <cstdint>

class Player;
class Spell;
class SpellInfo;

namespace Area52GapCloserCooldowns
{
bool Apply(Player* player, SpellInfo const* info, std::uint32_t itemId, Spell const* spell, bool infinite);
}

#endif
