/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef AREA52_STEWARD_H
#define AREA52_STEWARD_H
class Aura;
class Player;
class Unit;
namespace Area52Steward
{
bool Active(Player* player);
void Synchronize(Player* player);
bool PausesAlignedDuration(Aura const* aura);
bool TimingApplies(Player* player, unsigned spell);
bool AlignHealingBonus(Player* caster, unsigned aura, unsigned spell);
}
#endif
