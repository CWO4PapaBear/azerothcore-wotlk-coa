#pragma once
#include <cstdint>
#include <map>
#include <utility>
#include <tuple>
#include <array>
#include <limits>
#include <stdexcept>

namespace Area52TrickClient
{
using Key = std::pair<std::uint32_t, std::uint8_t>;
using Corrections = std::map<Key, std::int32_t>;
struct State
{
    Corrections applied;

    void ClientMapsCleared() { applied.clear(); }

    template<class Transport>
    void Reconcile(Corrections const& desired, Transport&& send)
    {

        for (auto const& [key, oldValue] : applied)
        {
            auto at = desired.find(key);
            std::int32_t value = at == desired.end() ? 0 : at->second;
            std::int64_t delta = std::int64_t(value) - oldValue;
            if (delta < std::numeric_limits<std::int32_t>::min() || delta > std::numeric_limits<std::int32_t>::max())
                return;
        }
        Corrections next = applied;
        for (auto const& [key, oldValue] : applied)
        {
            auto at = desired.find(key);
            std::int32_t value = at == desired.end() ? 0 : at->second;
            std::int64_t delta = std::int64_t(value) - oldValue;
            if (delta < std::numeric_limits<std::int32_t>::min() || delta > std::numeric_limits<std::int32_t>::max())
                continue;
            if (value != oldValue && send(key.first, key.second, std::int32_t(delta)))
            {
                if (value) next[key] = value;
                else next.erase(key);
            }
        }
        for (auto const& [key, value] : desired)
            if (value && !applied.count(key) && send(key.first, key.second, value))
                next[key] = value;
        applied.swap(next);
    }
};

inline std::int32_t ZeroPercentCorrection(std::int32_t sum)
{
    if (sum > std::numeric_limits<std::int32_t>::max() - 100)
        throw std::overflow_error("client percentage correction out of range");
    return sum > -100 ? -100 - sum : 0;
}

struct ModifierMirror
{
    std::map<std::tuple<std::uint32_t,std::uint8_t,std::uint8_t>,std::int32_t> familyPct;
    Corrections otherNamedPct;
    void SetFamilyPct(std::uint32_t family,std::uint8_t bit,std::uint8_t op,std::int32_t value)
    {
        if (bit >= 96) throw std::out_of_range("family modifier bit");
        familyPct[{family,bit,op}] = value;
    }
    std::int32_t Sum(std::uint32_t id,std::uint32_t family,std::array<std::uint32_t,3> const& mask,std::uint8_t op) const
    {
        std::int64_t total = 0;
        for (std::uint8_t bit=0; bit<96; ++bit)
            if (mask[bit/32] & (std::uint32_t(1) << (bit%32)))
            {
                auto it=familyPct.find({family,bit,op});
                if (it!=familyPct.end()) total+=it->second;
            }
        auto named=otherNamedPct.find({id,op});
        if (named!=otherNamedPct.end()) total+=named->second;
        if (total<std::numeric_limits<std::int32_t>::min() || total>std::numeric_limits<std::int32_t>::max()-100)
            throw std::overflow_error("client modifier aggregate out of range");
        return std::int32_t(total);
    }
    void ClientMapsCleared() { familyPct.clear();otherNamedPct.clear(); }
};

struct SessionState
{
    State percentage;
    State flat;
    ModifierMirror percentageMirror;
    ModifierMirror flatMirror;
    bool reconciling = false;
    bool closing = false;
    void ClientMapsCleared()
    {
        percentage.ClientMapsCleared();flat.ClientMapsCleared();
        percentageMirror.ClientMapsCleared();flatMirror.ClientMapsCleared();
        reconciling=false;closing=false;
    }
};
}
