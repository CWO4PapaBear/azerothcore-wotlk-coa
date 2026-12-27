// Copyright (C) AzerothCore, GNU AGPL v3
#pragma once
#include <cstdint>
#include <map>
#include <tuple>

// LoadFromDB and reconnect restore synchronously. Never retain the player or
// modifier beyond this stack frame. Entries are absolute totals, not deltas.
class LoginSpellModifiers
{
    using Key = std::tuple<uint16_t, uint8_t, uint8_t, uint32_t>;
    inline static thread_local LoginSpellModifiers* active = nullptr;
    LoginSpellModifiers* previous = active;
    void const* owner;
    std::map<Key, int32_t> totals;
public:
    explicit LoginSpellModifiers(void const* session) : owner(session) { active = this; }
    LoginSpellModifiers(LoginSpellModifiers const&) = delete;
    ~LoginSpellModifiers() { active = previous; }
    static bool Valid(uint8_t bit, uint8_t op, uint32_t family)
    {
        // Upper bound from the supported Area 52 client Spell.dbc.
        return bit < 96 && op < 32 && family <= 38;
    }
    static bool Hold(void const* session, uint16_t opcode, uint8_t bit, uint8_t op, int32_t value, uint32_t family)
    {
        if (!session || !active || active->owner != session)
            return false;
        active->totals[{opcode, bit, op, family}] = value;
        return true;
    }
    template<class Emit> void Flush(Emit emit)
    {
        owner = nullptr;
        for (auto const& [key, value] : totals)
            if (value) // client starts with cleared maps
                emit(std::get<0>(key), std::get<1>(key), std::get<2>(key), value, std::get<3>(key));
        totals.clear();
    }
};
