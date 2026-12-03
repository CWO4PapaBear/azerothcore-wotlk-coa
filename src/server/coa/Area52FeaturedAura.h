#ifndef AREA52_FEATURED_AURA_H
#define AREA52_FEATURED_AURA_H

#include "Area52FeaturedAuraData.h"
#include <charconv>
#include <cstdint>
#include <string_view>

namespace Area52Build
{
inline FeaturedAura const* FindFeaturedAura(std::uint32_t item)
{
    for (auto const& aura : FeaturedAuras)
        if (aura.Item == item)
            return &aura;
    return nullptr;
}

inline bool ReadFeaturedAura(std::string_view description, std::uint32_t& item)
{
    item = 0;
    constexpr std::string_view marker = "###AREA52_FEATURED_AURA\n";
    auto start = description.find(marker);
    if (start == std::string_view::npos)
        return true;
    if ((start && description[start - 1] != '\n')
        || description.find(marker, start + marker.size()) != std::string_view::npos)
        return false;
    start += marker.size();
    auto const end = description.find('\n', start);
    auto line = description.substr(start, end == std::string_view::npos ? end : end - start);
    if (!line.starts_with("1:"))
        return false;
    line.remove_prefix(2);
    auto const parsed = std::from_chars(line.data(), line.data() + line.size(), item);
    return !line.empty() && parsed.ec == std::errc{} && parsed.ptr == line.data() + line.size()
        && (!item || FindFeaturedAura(item));
}
}
#endif
