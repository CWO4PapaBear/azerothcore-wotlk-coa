#ifndef AREA52_FEATURED_OUTFITS_H
#define AREA52_FEATURED_OUTFITS_H

#include "Area52DraftAssignment.h"
#include <algorithm>
#include <array>
#include <map>
#include <string>
#include <vector>

namespace Area52Build
{
using OutfitCollection = std::map<std::string, std::vector<std::uint32_t>>;
constexpr std::array<std::uint32_t, 12> OutfitEquipmentCategories{1, 2, 4, 8, 11, 7, 9, 3, 10, 13, 14, 12};

inline std::string ArchetypeOutfitName(std::uint32_t archetype)
{
    for (auto const& row : CreationArchetypes)
        if (row.Id == archetype)
            return "Archetype: " + std::string(row.Name);
    return {};
}

inline bool IsArchetypeOutfitName(std::string const& name)
{
    for (auto const& row : CreationArchetypes)
        if (name == ArchetypeOutfitName(row.Id))
            return true;
    return false;
}

inline bool HasPersonalOutfit(OutfitCollection const& outfits, std::string const& name)
{
    auto const found = outfits.find(name);
    return found != outfits.end() && (!found->second.empty() || !IsArchetypeOutfitName(name));
}

inline std::size_t PersonalOutfitCount(OutfitCollection const& outfits)
{
    return std::count_if(outfits.begin(), outfits.end(), [](auto const& entry)
    {
        return !entry.second.empty() || !IsArchetypeOutfitName(entry.first);
    });
}

inline OutfitCollection AvailableOutfits(OutfitCollection const& personal, OutfitCollection const& archetypes)
{
    OutfitCollection result;
    for (auto const& [name, appearances] : personal)
        if (!appearances.empty() || !IsArchetypeOutfitName(name))
            result.emplace(name, appearances);
    for (auto const& [name, appearances] : archetypes)
        if (!personal.contains(name))
            result.emplace(name, appearances);
    return result;
}
}
#endif
