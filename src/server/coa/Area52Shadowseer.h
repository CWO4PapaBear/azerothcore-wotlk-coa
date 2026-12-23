/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#pragma once

#include <cstdint>

class Player;
class Spell;
class SpellInfo;

namespace Area52Shadowseer
{
extern bool MetadataEnabled;
bool InnerFocusBlocks(Player* player, SpellInfo const* info, Spell const* cast = nullptr);
bool BackdraftClientTarget(Player* player, std::uint32_t spell, std::uint32_t operation);
}
