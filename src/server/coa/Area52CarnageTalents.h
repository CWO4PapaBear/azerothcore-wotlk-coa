#ifndef AREA52_CARNAGE_TALENTS_H
#define AREA52_CARNAGE_TALENTS_H
#include <algorithm>
#include <cstdint>
namespace Area52CarnageTalents
{
inline bool SavageDefenseEvent(bool ownerActor, bool bear, bool critical, bool damage,
    bool melee, bool periodic, bool lacerate, bool primalGore)
{
    return ownerActor && bear && critical && damage &&
        ((!periodic && melee) || (periodic && lacerate && primalGore));
}
inline std::uint32_t SavageDefenseAmount(std::uint32_t maximumHealth, float attackPower,
    std::int32_t healthPercent, std::int32_t attackPowerPercent, bool berserk)
{
    float amount = float(maximumHealth) * std::max(healthPercent, 0) / 100.0f +
        std::max(attackPower, 0.0f) * std::max(attackPowerPercent, 0) / 100.0f;
    return std::uint32_t(amount * (berserk ? 2.0f : 1.0f));
}
}
#endif
