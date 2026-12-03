#ifndef AREA52_DRAFT_VANITY_RULES_H
#define AREA52_DRAFT_VANITY_RULES_H

#include <cstdint>
#include <map>
#include <set>

namespace Area52Build
{
struct DraftVanityLease
{
    std::uint64_t Build = 0;
    std::uint32_t Revision = 0;
    std::map<std::uint32_t, std::uint32_t> Applied;
    std::map<std::uint32_t, std::uint32_t> Previous;

    std::set<std::uint32_t> Entitlements;

    bool Contains(std::uint32_t appearance) const
    {
        if (Entitlements.contains(appearance))
            return true;
        for (auto const& [category, id] : Applied)
            if (id == appearance)
                return true;
        return false;
    }

    template<class Appearances, class Ownership>
    bool RestoreSelection(std::uint32_t category, std::uint32_t appearance,
        Appearances& active, Ownership const& permanent)
    {
        if (!Entitlements.contains(appearance) || !appearance || active[category] == appearance)
            return false;
        if (permanent.contains(active[category]) || !Previous.contains(category))
            Previous[category] = active[category];
        active[category] = appearance;
        return true;
    }

    template<class Appearances, class Ownership>
    bool Synchronize(std::uint64_t build, std::uint32_t revision,
        std::map<std::uint32_t, std::uint32_t> const& desired,
        Appearances& active, Ownership const& permanent,
        std::set<std::uint32_t> const& entitlements = {})
    {
        if (Build == build && Revision == revision && Applied == desired && Entitlements == entitlements)
            return false;
        for (auto const& [category, appearance] : Applied)
            if (active[category] == appearance && !permanent.contains(appearance))
            {
                auto const previous = Previous.at(category);
                active[category] = permanent.contains(previous) ? previous : 0;
            }
        for (auto const& [category, previous] : Previous)
            if (Entitlements.contains(active[category]) && !permanent.contains(active[category]))
                active[category] = permanent.contains(previous) ? previous : 0;
        Entitlements = entitlements;
        Applied = desired;
        Previous.clear();
        Build = build;
        Revision = revision;
        for (auto const& [category, appearance] : Applied)
        {
            Previous[category] = active[category];
            active[category] = appearance;
        }
        return true;
    }

    template<class Ownership>
    std::uint32_t PersistentAppearance(std::uint32_t category,
        std::uint32_t active, Ownership const& permanent) const
    {
        if (!active || permanent.contains(active))
            return active;
        auto const previous = Previous.find(category);
        return Contains(active) && previous != Previous.end() && permanent.contains(previous->second) ? previous->second : 0;
    }
};
}
#endif
