#ifndef AREA52_THUNDERPAW_H
#define AREA52_THUNDERPAW_H
#include "ObjectGuid.h"
#include <cstdint>
#include <list>
class Unit;
class SpellInfo;
class Spell;
class WorldObject;
namespace Area52Thunderpaw
{
bool ForkedLightning(Spell const* spell);
bool SelectForkedTargets(Spell* spell, std::list<WorldObject*>& targets,
    std::list<WorldObject*>& candidates, WorldObject* source, std::uint32_t jumps, float radius);
float ForkedMultiplier(Spell const* spell, ObjectGuid target, float sequential, float step);
std::uint32_t PetDamage(Unit* attacker, std::uint32_t damage);
void GenerateVolatileDischarge(Unit* attacker, Unit* target, SpellInfo const* info, std::uint32_t damage);
float DischargeMultiplier(Spell const* spell);
float NonManaCostCorrection(Unit const* caster, SpellInfo const* info);
void EmpoweredHit(Unit* attacker, Unit* target, SpellInfo const* info, std::uint32_t damage);
void EmpoweredAfterCast(Spell* spell);
}
#endif
