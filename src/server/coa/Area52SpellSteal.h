#ifndef AREA52_SPELL_STEAL_H
#define AREA52_SPELL_STEAL_H
#include "SpellInfo.h"

namespace Area52SpellSteal
{
constexpr uint32 SourceSpell = 30449;

inline bool CanRetainSource(bool area52, bool selfOwned, SpellInfo const* info, uint32 source)
{
    return area52 && selfOwned && source == SourceSpell && info &&
        info->Dispel == DISPEL_MAGIC && !info->IsPassive() && info->IsPositive() &&
        !info->HasAttribute(SPELL_ATTR4_CANNOT_BE_STOLEN);
}
}
#endif
