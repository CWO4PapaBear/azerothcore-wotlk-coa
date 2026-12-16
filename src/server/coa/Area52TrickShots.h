#ifndef AREA52_TRICK_SHOTS_H
#define AREA52_TRICK_SHOTS_H
#include <cstdint>
class Player;
class Spell;
class SpellInfo;
namespace Area52TrickShots
{
bool Owns(Player const* owner);
bool Focused(Player const* owner, SpellInfo const* info);
bool Multi(Player const* owner, SpellInfo const* info);
bool UsesLockAndLoad(Spell* spell);
bool SkipAmmo(Spell* spell);
bool Empowered(Spell const* spell);
void Capture(Spell* spell);
void ChainTargets(Spell* spell, std::uint32_t& count);
void Synchronize(Player* owner);
bool Ready();
void RefreshMetadata();
}
#endif
