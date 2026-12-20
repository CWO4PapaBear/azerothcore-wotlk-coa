#ifndef AREA52_BOT_WAKE_SCHEDULE_H
#define AREA52_BOT_WAKE_SCHEDULE_H

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <set>
#include <vector>
#include <utility>

class Area52BotWakeSchedule
{
public:
    using Clock = std::chrono::steady_clock;
    struct Bot
    {
        std::uint32_t id;
        std::uint32_t faction;
        std::uint32_t role;
        bool online;
        bool eligible;
    };

    void Observe(bool enabled, bool present, Clock::time_point now)
    {
        if (!enabled || !present)
        {
            armed = false;
            pending.clear();
            preferredFaction = 0;
        }
        else if (!armed)
        {
            armed = true;
            next = now + std::chrono::minutes(1);
        }
    }

    bool Due(Clock::time_point now) const { return armed && now >= next; }

    std::vector<std::uint32_t> Take(Clock::time_point now, std::uint32_t room, std::vector<Bot> bots)
    {
        if (!Due(now))
            return {};
        next = now + std::chrono::minutes(1);
        std::sort(bots.begin(), bots.end(), [](Bot const& a, Bot const& b) { return a.id < b.id; });
        std::set<std::uint32_t> ids;
        for (auto const& bot : bots)
            if (!bot.id || !ids.insert(bot.id).second || bot.faction > 1 || bot.role < 1 || bot.role > 3)
                return {};
        auto missing = [&](std::vector<std::uint32_t> const& party, bool& valid)
        {
            std::vector<std::uint32_t> result;
            valid = true;
            for (auto id : party)
            {
                auto it = std::find_if(bots.begin(), bots.end(), [id](Bot const& b) { return b.id == id; });
                if (it == bots.end() || (!it->online && !it->eligible))
                {
                    valid = false;
                    return result;
                }
                if (!it->online)
                    result.push_back(id);
            }
            return result;
        };
        if (!pending.empty())
        {
            bool valid;
            auto retry = missing(pending, valid);
            if (!valid || retry.size() > room)
                return {};
            if (!retry.empty())
                return retry;
            pending.clear();
        }
        for (unsigned attempt = 0; attempt < 2; ++attempt)
        {
            unsigned faction = (preferredFaction + attempt) % 2;
            std::array<std::vector<std::uint32_t>, 3> roles;
            for (auto const& bot : bots)
                if (bot.faction == faction)
                    roles[bot.role - 1].push_back(bot.id);
            auto count = std::min({roles[0].size(), roles[1].size(), roles[2].size() / 3});
            for (std::size_t index = 0; index < count; ++index)
            {
                std::vector<std::uint32_t> party{roles[0][index], roles[1][index], roles[2][3 * index],
                    roles[2][3 * index + 1], roles[2][3 * index + 2]};
                bool valid;
                auto selected = missing(party, valid);
                if (!valid || selected.empty() || selected.size() > room)
                    continue;
                pending = std::move(party);
                preferredFaction = 1 - faction;
                return selected;
            }
        }
        return {};
    }

private:
    bool armed = false;
    unsigned preferredFaction = 0;
    Clock::time_point next{};
    std::vector<std::uint32_t> pending;
};

#endif
