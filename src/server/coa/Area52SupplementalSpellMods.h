/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef AREA52_SUPPLEMENTAL_SPELL_MODS_H
#define AREA52_SUPPLEMENTAL_SPELL_MODS_H
#include <array>
#include <cstdint>
namespace Area52SupplementalSpellMods
{
struct Entry
{
    std::uint32_t Modifier;
    std::uint32_t Operation;
    std::uint32_t Original;
    std::uint32_t Family;
    std::array<std::uint32_t, 3> Mask;
};
inline constexpr std::array<Entry, 1> Entries = {{
    {965365, 0, 2912, 7, {4, 0, 0}},
}};
}
#endif
