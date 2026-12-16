#ifndef AREA52_FEATURED_PETS_H
#define AREA52_FEATURED_PETS_H
#include <cstdint>
#include "Area52FeaturedPetCatalog.h"
#include <charconv>
#include <string_view>
namespace Area52Build
{
inline std::uint32_t FeaturedHunterPet(std::uint32_t selection, std::uint32_t archetype)
{
    if (selection == UINT32_MAX)
    {
        switch (archetype)
        {
            case 17: return 1042;
            case 84: return 24747;
            case 85: return 35189;
            case 139: return 9906554;
            case 140: return 1999412;
            default: return 0;
        }
    }
    switch (selection)
    {
        case 1042: return 1042;
        case 24747: return 24747;
        case 35189: return 35189;
        case 6554: return 9906554;
        case 1999412: return 1999412;
        default: return CatalogCombatPet(selection) ? selection : 0;
    }
}
inline std::uint32_t FeaturedPetAppearance(std::uint32_t selection)
{
    switch (selection)
    {
        case 74491: return 61374;
        case 16941: return 47677;
        case 18683: return 51229;
        case 80854: return 51230;
        default: return 0;
    }
}
inline bool ReadFeaturedCombatPet(std::string_view description, std::uint32_t legacy, bool explicitCosmetics,
    std::uint32_t& selection)
{
    selection = explicitCosmetics ? 0 : legacy;
    constexpr std::string_view marker = "###AREA52_FEATURED_COMBAT_PET\n";
    auto const start = description.find(marker);
    if (start == std::string_view::npos)
        return description.find("###AREA52_FEATURED_COMBAT_PET") == std::string_view::npos;
    if ((start && description[start - 1] != '\n') || description.find(marker, start + marker.size()) != std::string_view::npos)
        return false;
    auto value = description.substr(start + marker.size());
    value = value.substr(0, value.find('\n'));
    if (!value.starts_with("1:"))
        return false;
    value.remove_prefix(2);
    auto const parsed = std::from_chars(value.data(), value.data() + value.size(), selection);
    return parsed.ec == std::errc() && parsed.ptr == value.data() + value.size()
        && (selection == 0 || selection == UINT32_MAX || FeaturedHunterPet(selection, 0));
}
inline bool ValidFeaturedPet(std::uint32_t selection)
{
    return selection == 0 || selection == UINT32_MAX
        || FeaturedHunterPet(selection, 0) || FeaturedPetAppearance(selection);
}
}
#endif
