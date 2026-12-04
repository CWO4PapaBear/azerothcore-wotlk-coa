#ifndef AREA52_FEATURED_SET_VARIANTS_H
#define AREA52_FEATURED_SET_VARIANTS_H

#include "Area52FeaturedRewards.h"
#include "Area52FeaturedSetDefaults.h"
#include <algorithm>
#include <vector>
#include <utility>

namespace Area52Build
{
constexpr std::string_view FeaturedSetsMarker = "###AREA52_FEATURED_SETS\n";
using FeaturedSetItems = std::array<std::uint32_t, 12>;
struct FeaturedSetVariant
{
    std::uint32_t Race = 0, Gender = 2, HideHelmet = 2;
    FeaturedSetItems Items{};
    bool operator==(FeaturedSetVariant const&) const = default;
};

inline bool FeaturedSetRace(std::uint32_t race)
{
    return race <= 11 && race != 9;
}

inline bool ReadFeaturedSetVariants(std::string_view description, std::vector<FeaturedSetVariant>& variants)
{
    variants.clear();
    auto start = description.find(FeaturedSetsMarker);
    if (start == std::string_view::npos)
        return description.find("###AREA52_FEATURED_SETS") == std::string_view::npos;
    if (description.find("###AREA52_FEATURED_SETS") != start
        || (start && description[start - 1] != '\n')
        || description.find("###AREA52_FEATURED_SETS", start + FeaturedSetsMarker.size()) != std::string_view::npos)
        return false;
    start += FeaturedSetsMarker.size();
    auto const end = description.find('\n', start);
    auto line = description.substr(start, end == std::string_view::npos ? end : end - start);
    if (line == "1")
        return true;
    if (!line.starts_with("1;") || line.size() == 2)
        return false;
    line.remove_prefix(2);
    while (!line.empty())
    {
        if (variants.size() == 33)
            return false;
        auto const separator = line.find(';');
        auto values = line.substr(0, separator);
        std::array<std::uint32_t, 15> fields{};
        for (std::size_t i = 0; i < fields.size(); ++i)
        {
            auto const comma = values.find(',');
            auto const token = values.substr(0, comma);
            auto const parsed = std::from_chars(token.data(), token.data() + token.size(), fields[i]);
            if (token.empty() || parsed.ec != std::errc{} || parsed.ptr != token.data() + token.size()
                || (i + 1 == fields.size()) != (comma == std::string_view::npos))
                return false;
            if (comma != std::string_view::npos)
                values.remove_prefix(comma + 1);
        }
        if (!FeaturedSetRace(fields[0]) || fields[1] > 2 || fields[2] > 2)
            return false;
        if (std::any_of(variants.begin(), variants.end(), [&](auto const& row)
            { return row.Race == fields[0] && row.Gender == fields[1]; }))
            return false;
        FeaturedSetVariant row;
        row.Race = fields[0];
        row.Gender = fields[1];
        row.HideHelmet = fields[2];
        std::copy_n(fields.begin() + 3, 12, row.Items.begin());
        variants.push_back(row);
        if (separator == std::string_view::npos)
            break;
        line.remove_prefix(separator + 1);
        if (line.empty())
            return false;
    }
    return true;
}

inline bool ResolveDefaultFeaturedSet(std::uint32_t archetype, std::uint32_t race, std::uint32_t gender,
    FeaturedRewardItems& items, bool& hideHelmet)
{
    auto const found = std::find_if(FeaturedSetDefaults.begin(), FeaturedSetDefaults.end(), [&](auto const& row)
        { return row.Archetype == archetype && row.Race == race && row.Gender == gender; });
    if (found == FeaturedSetDefaults.end())
        return false;
    std::copy(found->Items.begin(), found->Items.end(), items.begin());
    hideHelmet = found->HideHelmet;
    return true;
}

inline bool ResolveFeaturedSet(std::string_view description, std::uint32_t archetype,
    std::uint32_t race, std::uint32_t gender, FeaturedRewardItems& items, bool& hideHelmet)
{
    std::vector<FeaturedSetVariant> variants;
    if (!ReadFeaturedRewards(description, items) || !ReadFeaturedSetVariants(description, variants)
        || !race || !FeaturedSetRace(race) || gender > 1)
        return false;
    FeaturedRewardItems defaults{};
    hideHelmet = false;
    bool const hasDefaults = ResolveDefaultFeaturedSet(archetype, race, gender, defaults, hideHelmet);
    bool const explicitVariants = description.find(FeaturedSetsMarker) != std::string_view::npos;
    if (explicitVariants && !hasDefaults)
        return false;
    if (hasDefaults && description.find("###AREA52_FEATURED_VANITY\n") == std::string_view::npos)
        std::copy_n(defaults.begin(), 12, items.begin());
    if (!explicitVariants)
    {
        if (hasDefaults)
            for (std::size_t slot = 0; slot < 12; ++slot)
                if (std::any_of(FeaturedSetDefaults.begin(), FeaturedSetDefaults.end(), [&](auto const& row)
                    { return row.Archetype == archetype && row.Items[slot] != defaults[slot]; }))
                    items[slot] = defaults[slot];
        return true;
    }
    for (auto const key : {std::pair{0u, 2u}, std::pair{0u, gender},
        std::pair{race, 2u}, std::pair{race, gender}})
        for (auto const& row : variants)
            if (row.Race == key.first && row.Gender == key.second)
            {
                std::copy(row.Items.begin(), row.Items.end(), items.begin());
                if (row.HideHelmet != 2)
                    hideHelmet = row.HideHelmet == 1;
            }
    return true;
}
}
#endif
