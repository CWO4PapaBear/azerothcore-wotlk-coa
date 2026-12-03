/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef AREA52_STEWARD_RULES_H
#define AREA52_STEWARD_RULES_H
#include <algorithm>
#include <cstdint>
#include <limits>
#include <optional>
namespace Area52Steward
{
inline constexpr std::uint32_t Enchant = 986162;
inline constexpr std::uint32_t Align = 986163;
inline constexpr std::uint32_t TimeBind = 986164;
inline constexpr std::uint32_t SynchronizeSpell = 986165;
inline constexpr std::uint32_t Distortion = 986166;
inline constexpr std::uint32_t Eternity = 986167;
inline constexpr std::uint32_t Aligned = 986160;
inline constexpr std::uint32_t TimeBound = 986161;
inline constexpr std::uint32_t EnergyDrain = 986169;
inline constexpr std::uint32_t Wave = 986173;
struct Cost
{
    std::uint32_t Spell;
    std::uint32_t Energy;
    std::uint32_t Requires;
};
inline constexpr Cost Costs[] = {{Align, 5, 8921}, {TimeBind, 30, 139}, {SynchronizeSpell, 70, 5143}};
inline std::optional<Cost> FindCost(std::uint32_t spell)
{
    for (auto const& cost : Costs)
        if (cost.Spell == spell)
            return cost;
    return {};
}
}
#endif
