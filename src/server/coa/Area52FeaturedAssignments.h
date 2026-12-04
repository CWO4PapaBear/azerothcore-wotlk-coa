#ifndef AREA52_FEATURED_ASSIGNMENTS_H
#define AREA52_FEATURED_ASSIGNMENTS_H

#include "Area52FeaturedRewards.h"
#include "Area52FeaturedReady.h"
#include "Area52FeaturedIncarnations.h"
#include <string>

namespace Area52Build
{
constexpr std::uint32_t FeaturedAssignmentGlobal = 1999799;

inline bool AppendFeaturedAssignment(std::string& snapshot, std::uint32_t archetype, bool ready,
    std::string_view description)
{
    bool explicitlyReady = false;
    if (!ReadFeaturedReady(description, explicitlyReady))
        return false;
    ready = ready && explicitlyReady;
    FeaturedRewardItems items;
    FeaturedPreviewEffects incarnations, preview;
    if (!archetype || archetype > 256 || !ReadFeaturedRewards(description, items)
        || !ReadFeaturedIncarnations(description, incarnations) || !ReadFeaturedPreview(description, preview))
        return false;
    bool const explicitItems = description.find("###AREA52_FEATURED_VANITY\n") != std::string_view::npos;
    std::string row = std::to_string(archetype) + "," + (ready ? "1," : "0,") + (explicitItems ? "1" : "0");
    for (std::size_t index = 0; index < FeaturedRewardLevels.size() + 1; ++index)
        row += "," + std::to_string(items[index]);
    for (auto appearance : incarnations)
        row += "," + std::to_string(appearance);
    row += "," + std::to_string(preview[0]) + ";";
    if (snapshot.size() + row.size() > 24000)
        return false;
    snapshot += row;
    return true;
}
}
#endif
