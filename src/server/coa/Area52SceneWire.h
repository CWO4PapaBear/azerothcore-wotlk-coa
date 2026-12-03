#ifndef AREA52_SCENE_WIRE_H
#define AREA52_SCENE_WIRE_H

#include "Area52CreationPreview.h"
#include "Area52SceneIncarnationDefaults.h"
#include <map>
#include <string>

namespace Area52Build
{
constexpr std::uint16_t SceneGlobalOpcode = 0x676;
constexpr std::uint32_t SceneGlobalBase = 1999800;

inline void ResolveSceneIncarnation(CreationPreviewRow& row, bool auraDefault, bool stanceDefault)
{
    for (auto const& shape : SceneIncarnationDefaults)
    {
        if (shape[0] != row[14] || shape[1] != row[2])
            continue;
        if (auraDefault)
            row[11] = shape[2];
        if (stanceDefault)
            row[12] = shape[3];
        break;
    }
}

inline bool AppendSceneWire(std::map<std::uint32_t, std::string>& scenes,
    CreationPreviewRow const& row, CreationPreviewRow const& baseline, std::string_view description)
{
    FeaturedPreviewEffects preview;
    if (!ReadFeaturedPreview(description, preview))
        return false;
    auto& text = scenes[row[1]];
    if (text.empty())
        text = "1";
    text += ";";
    std::array<std::uint32_t, 11> values{
        row[2], row[3], row[11], row[12], row[13], row[14], row[15], preview[2], preview[3],
        baseline[11], baseline[12]};
    for (std::size_t i = 0; i < values.size(); ++i)
    {
        if (i)
            text += ",";
        text += std::to_string(values[i]);
    }
    return text.size() <= 8192 && row[1] < 256;
}
}
#endif
