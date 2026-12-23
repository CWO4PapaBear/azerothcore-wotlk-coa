/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */

#ifndef ASCENSION_TAMING_H
#define ASCENSION_TAMING_H

#include <cstdint>

class Player;
class Unit;

namespace AscensionTaming
{
bool IsArea52Domination(Unit const* caster, std::uint32_t spell);
bool HasDominationAttention(Unit const* caster, Unit const* target, std::uint32_t spell);
std::uint32_t DominationPeriod(Unit const* caster, std::uint32_t spell, std::uint8_t effect, std::uint32_t period);
void BeginDomination(Unit* caster, Unit* target, std::uint32_t spell);
char const* SelectWardrobeBeast(Player* player, std::uint32_t entry, std::uint32_t summon, std::uint32_t dismiss, std::uint32_t abandon = 0);
char const* SummonCosmeticPet(Player* player, std::uint32_t tier, std::uint32_t entry, bool creatureName = false, std::uint32_t abandon = 0);
}

#endif
