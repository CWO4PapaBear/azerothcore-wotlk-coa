#ifndef AREA52_BEAST_CLEAVE_H
#define AREA52_BEAST_CLEAVE_H

class AuraEffect;
class SpellInfo;

namespace Area52BeastCleave
{
bool PermissionAffectsSpell(AuraEffect const* effect, SpellInfo const* spell);
}

#endif
