#ifndef AREA52_FEATURED_READY_H
#define AREA52_FEATURED_READY_H
#include <string_view>
namespace Area52Build
{
inline bool ReadFeaturedReady(std::string_view description, bool& ready)
{
    ready = false;
    constexpr std::string_view marker = "###AREA52_FEATURED_READY";
    auto start = description.find(marker);
    if (start == std::string_view::npos)
        return true;
    if ((start && description[start - 1] != '\n')
        || description.find(marker, start + marker.size()) != std::string_view::npos)
        return false;
    start += marker.size();
    if (start == description.size() || description[start] != '\n')
        return false;
    ++start;
    auto end = description.find('\n', start);
    auto line = description.substr(start, end == std::string_view::npos ? end : end - start);
    if (line != "1:0" && line != "1:1")
        return false;
    ready = line == "1:1";
    return true;
}
inline bool ValidFeaturedReady(std::string_view description, bool featured)
{
    bool ready = false;
    return ReadFeaturedReady(description, ready)
        && (featured || description.find("###AREA52_FEATURED_READY") == std::string_view::npos);
}
}
#endif
