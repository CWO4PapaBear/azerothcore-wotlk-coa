#ifndef PLAYERBOTS_AREA52_DUNGEON_POOL_H
#define PLAYERBOTS_AREA52_DUNGEON_POOL_H

#include <algorithm>
#include <array>
#include <cstdint>
#include <map>
#include <optional>
#include <set>
#include <vector>

namespace Area52DungeonPool
{
using Id = std::uint64_t;
constexpr std::size_t Capacity = 20;

struct Request
{
    Id queue = 0;
    Id leader = 0;
    std::uint32_t level = 0;
    std::uint32_t faction = 0;
    std::set<std::uint32_t> dungeons;
    std::map<Id, std::uint32_t> humans;
    bool operator==(Request const&) const = default;
};

struct Bot
{
    Id id = 0;
    std::uint32_t faction = 0;
    std::uint32_t role = 0;
    bool available = false;
};

inline std::optional<std::array<unsigned, 3>> MissingRoles(std::vector<std::uint32_t> const& roles,
    std::size_t index = 0, std::array<unsigned, 3> remaining = { 1, 1, 3 })
{
    if (roles.size() > 5)
        return std::nullopt;
    if (index == roles.size())
        return remaining;
    for (unsigned slot = 0; slot < 3; ++slot)
        if (remaining[slot] && (roles[index] & (2u << slot)))
        {
            auto next = remaining;
            --next[slot];
            if (auto result = MissingRoles(roles, index + 1, next))
                return result;
        }
    return std::nullopt;
}

class Pool
{
public:
    struct Reservation : Request
    {
        std::uint32_t assignedRole;
    };
    std::map<Id, Reservation> reservations;

    std::vector<Id> Release(Id queue)
    {
        std::vector<Id> released;
        for (auto it = reservations.begin(); it != reservations.end();)
            if (it->second.queue == queue)
            {
                released.push_back(it->first);
                it = reservations.erase(it);
            }
            else
                ++it;
        return released;
    }

    bool Reserve(Request const& request, std::vector<Bot> const& bots)
    {
        if (!request.queue || !request.leader || request.level < 15 || request.level > 80 ||
            request.dungeons.empty() || request.humans.empty() || request.humans.size() >= 5 ||
            !request.humans.contains(request.leader) || bots.size() > Capacity)
            return false;
        std::vector<std::uint32_t> roles;
        for (auto const& [id, role] : request.humans)
            roles.push_back(role);
        auto missing = MissingRoles(roles);
        if (!missing)
            return false;
        std::set<Id> ids;
        for (Bot const& bot : bots)
            if (!bot.id || !ids.insert(bot.id).second)
                return false;
        for (auto const& [id, reservation] : reservations)
            if (reservation.queue == request.queue)
            {
                if (reservation != request)
                    return false;
                auto bot = std::find_if(bots.begin(), bots.end(), [id](Bot const& value) { return value.id == id; });
                if (bot == bots.end() || reservation.assignedRole < 1 || reservation.assignedRole > 3 ||
                    !(*missing)[reservation.assignedRole - 1])
                    return false;
                --(*missing)[reservation.assignedRole - 1];
            }
        std::map<Id,std::uint32_t> selected;
        for (Bot const& bot : bots)
            if (bot.available && bot.faction == request.faction && bot.role >= 1 && bot.role <= 3 &&
                !reservations.contains(bot.id) && (*missing)[bot.role - 1])
            {
                --(*missing)[bot.role - 1];
                selected.emplace(bot.id,bot.role);
            }
        for (Bot const& bot : bots)
        {
            if (!bot.available || bot.faction != request.faction || bot.role < 1 || bot.role > 3 ||
                reservations.contains(bot.id) || selected.contains(bot.id))
                continue;
            for (unsigned role = 1; role <= 3; ++role)
                if ((*missing)[role - 1])
                {
                    --(*missing)[role - 1];
                    selected.emplace(bot.id,role);
                    break;
                }
        }
        if ((*missing)[0] || (*missing)[1] || (*missing)[2] || reservations.size() + selected.size() > Capacity)
            return false;
        for (auto const& [id, role] : selected)
            reservations.emplace(id, Reservation{request, role});
        return true;
    }

    bool CanMatch(std::set<Id> const& queues) const
    {
        for (Id id : queues)
            if (auto found = reservations.find(id); found != reservations.end() &&
                !queues.contains(found->second.queue))
                return false;
        return true;
    }
};
}
#endif
