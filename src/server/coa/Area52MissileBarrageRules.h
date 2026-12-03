/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef AREA52_MISSILE_BARRAGE_RULES_H
#define AREA52_MISSILE_BARRAGE_RULES_H
#include <array>
#include <cstdint>
namespace Area52MissileBarrage
{
inline constexpr std::array<std::uint32_t, 3> Ranks = {44404, 54486, 54488};
inline constexpr std::array<std::uint32_t, 3> EnhancedChance = {854480, 854481, 854482};
inline constexpr std::array<std::uint32_t, 3> OrbChance = {854489, 854490, 854491};
inline constexpr std::array<std::uint32_t, 3> EnhancedRoots = {30451, 2912, 954800};
inline constexpr std::array<std::uint32_t, 6> OrdinaryRoots = {44425, 133, 116, 31589, 8921, 44614};
inline bool OrbPayload(std::uint32_t spell)
{
    return spell == 955034 || (spell >= 955048 && spell <= 955053);
}
template<class Matches>
std::uint32_t ChanceSource(std::uint32_t aura, Matches matches, std::uint32_t spell = 0)
{
    for (std::size_t i = 0; i < Ranks.size(); ++i)
    {
        if (aura != Ranks[i])
            continue;
        for (auto root : EnhancedRoots)
            if (matches(root))
                return EnhancedChance[i];
        if (OrbPayload(spell))
            return OrbChance[i];
        for (auto root : OrdinaryRoots)
            if (matches(root))
                return aura;
    }
    return 0;
}
}
#endif
