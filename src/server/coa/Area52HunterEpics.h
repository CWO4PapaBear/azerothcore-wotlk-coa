#ifndef AREA52_HUNTER_EPICS_H
#define AREA52_HUNTER_EPICS_H
class AuraEffect;
class SpellInfo;
namespace Area52HunterEpics
{
bool SpotPermission(AuraEffect const* effect, SpellInfo const* info);
bool BeastPeriodicPermission(AuraEffect const* effect, SpellInfo const* info);
}
#endif
