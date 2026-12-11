#ifndef MANASTORM_AREA52_CACHE_PROFILE_H
#define MANASTORM_AREA52_CACHE_PROFILE_H
#include <array>
#include <cstdint>
namespace ManastormArea52CacheProfile
{
struct Mapping { std::uint32_t Original; std::uint32_t Reward; };
inline constexpr std::array<Mapping, 28> Endgame = {{
    {1278050, 1987004},
    {1278051, 1987005},
    {1278052, 1987006},
    {1278053, 1987007},
    {1278054, 1987008},
    {1278055, 1987009},
    {1278056, 1987010},
    {1278058, 1987011},
    {1278059, 1987012},
    {1278060, 1987013},
    {1278061, 1987014},
    {1278063, 1987015},
    {1278064, 1987016},
    {1278065, 1987017},
    {1278066, 1987018},
    {1278068, 1987019},
    {1278069, 1987020},
    {1278070, 1987021},
    {1278072, 1987022},
    {1278073, 1987023},
    {1278074, 1987024},
    {1278075, 1987025},
    {1278077, 1987026},
    {1278078, 1987027},
    {1278079, 1987028},
    {1278081, 1987029},
    {1278082, 1987030},
    {1278083, 1987031},
}};
inline constexpr bool RecipientEndgame(bool runEndgame, std::uint32_t level, std::uint32_t cap, bool area52)
{
    // Mixed-level parties retain their run track, but each recipient gets level-appropriate gear.
    return runEndgame && (!area52 || cap != 80 || level >= 80);
}
inline constexpr std::uint32_t Translate(std::uint32_t entry, std::uint32_t cap, bool area52)
{
    if (area52 && cap == 80)
        for (auto const& row : Endgame)
            if (row.Original == entry) return row.Reward;
    return entry;
}
inline constexpr std::uint32_t Original(std::uint32_t entry)
{
    for (auto const& row : Endgame)
        if (row.Reward == entry) return row.Original;
    return entry;
}
inline constexpr bool IsNewCache(std::uint32_t entry)
{
    return entry >= 1987000 && entry <= 1987031;
}
}
#endif
