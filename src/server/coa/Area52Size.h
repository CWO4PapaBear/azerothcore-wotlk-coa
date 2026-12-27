#ifndef AREA52_SIZE_H
#define AREA52_SIZE_H
#include <algorithm>
#include <cstdint>
namespace Area52Size
{
constexpr std::uint32_t Giant = 991760;
inline bool IsAvatar(std::uint32_t spell)
{
    return spell == 86380 || spell == 886380;
}
inline float Multiplier(unsigned level, bool giant, bool avatar)
{
    float scale = giant ? 1.1f + 0.9f * (std::clamp(level, 1u, 80u) - 1) / 79.0f : 1.0f;
    return avatar ? scale * 1.5f : scale;
}
template<class UnitType>
float ActiveMultiplier(UnitType const& unit)
{
    bool giant = false;
    bool avatar = false;
    for (auto const* effect : unit.GetAuraEffectsByType(SPELL_AURA_MOD_SCALE))
        giant = giant || effect->GetId() == Giant;
    for (auto const* effect : unit.GetAuraEffectsByType(SPELL_AURA_MOD_DAMAGE_PERCENT_DONE))
        avatar = avatar || IsAvatar(effect->GetId());
    return Multiplier(unit.GetLevel(), giant, avatar);
}
}
#endif
