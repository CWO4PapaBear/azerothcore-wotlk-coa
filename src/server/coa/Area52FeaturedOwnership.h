#ifndef AREA52_FEATURED_OWNERSHIP_H
#define AREA52_FEATURED_OWNERSHIP_H

#include <cstdint>
#include <string>
#include <string_view>

namespace Area52Build
{
inline bool CanEditFeaturedRecord(std::uint32_t owner, std::uint32_t account, bool gm, bool featured)
{
    return featured ? gm : owner != 0 && owner == account;
}

inline bool ReadFeaturedAuthor(std::string const& description, std::string const& previous, std::string& author)
{
    constexpr std::string_view marker = "###AREA52_FEATURED_AUTHOR\n";
    auto const start = description.find(marker);
    if (start == std::string::npos)
    {
        author = previous;
        return description.find("###AREA52_FEATURED_AUTHOR") == std::string::npos;
    }
    if ((start && description[start - 1] != '\n') || description.find(marker, start + marker.size()) != std::string::npos)
        return false;
    auto const end = description.find("###", start + marker.size());
    author = description.substr(start + marker.size(), end == std::string::npos ? end : end - start - marker.size());
    while (!author.empty() && (author.back() == '\n' || author.back() == '\r'))
        author.pop_back();
    if (author.empty() || author.size() > 64 || author.front() == ' ' || author.back() == ' ')
        return false;
    for (unsigned char c : author)
        if (c < 32 || c == 127 || c == '|' || c == '#')
            return false;
    return true;
}
}

#endif
