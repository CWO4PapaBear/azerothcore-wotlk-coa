#ifndef AREA52_FEATURED_COSMETIC_REWARDS_H
#define AREA52_FEATURED_COSMETIC_REWARDS_H

#include "Area52FeaturedAura.h"
#include <array>

namespace Area52Build
{
using FeaturedCosmeticItems = std::array<std::uint32_t, 6>;

inline bool ReadFeaturedCosmetics(std::string_view description, FeaturedCosmeticItems& items, bool* explicitSix = nullptr)
{
    items.fill(0);
    if (explicitSix)
        *explicitSix = false;
    constexpr std::string_view marker = "###AREA52_FEATURED_COSMETICS\n";
    auto start = description.find(marker);
    if (start == std::string_view::npos)
        return ReadFeaturedAura(description, items[0]);
    if ((start && description[start - 1] != '\n')
        || description.find(marker, start + marker.size()) != std::string_view::npos)
        return false;
    start += marker.size();
    auto const end = description.find('\n', start);
    auto values = description.substr(start, end == std::string_view::npos ? end : end - start);
    bool const six = values.starts_with("2:");
    if (explicitSix)
        *explicitSix = six;
    std::size_t const count = six ? items.size() : 3;
    if (!six && !values.starts_with("1:"))
        return false;
    values.remove_prefix(2);
    for (std::size_t index = 0; index < count; ++index)
    {
        auto const comma = values.find(',');
        auto const value = values.substr(0, comma);
        auto const parsed = std::from_chars(value.data(), value.data() + value.size(), items[index]);
        if (value.empty() || parsed.ec != std::errc{} || parsed.ptr != value.data() + value.size())
            return false;
        for (std::size_t previous = 0; previous < index; ++previous)
            if (items[index] && items[index] == items[previous])
                return false;
        if (index + 1 == count)
            return comma == std::string_view::npos;
        if (comma == std::string_view::npos)
            return false;
        values.remove_prefix(comma + 1);
    }
    return false;
}
}
#endif
