#ifndef AREA52_STEWARD_SPELL_LEVELS_H
#define AREA52_STEWARD_SPELL_LEVELS_H
#include <cstdint>

namespace Area52StewardSpellLevels
{
inline std::uint32_t RequiredLevel(std::uint32_t spell, std::uint32_t fallback)
{
    switch (spell)
    {
        case 955028: return 77;
        case 955029: return 80;
        default: return fallback;
    }
}

template<class Spell>
void Apply(Spell* info, bool enabled)
{
    if (!info || !enabled)
        return;
    info->BaseLevel = RequiredLevel(info->Id, info->BaseLevel);
    info->SpellLevel = RequiredLevel(info->Id, info->SpellLevel);
}
}
#endif
