#pragma once
#include <cstdint>
#include "NamedClientCatalog.h"
class Player;
class Unit;
namespace Area52TrickClient
{
void InitializeCatalog();
bool Ready();
void Refresh(Player* player);
void AuraChanged(Unit* target, std::uint32_t auraId);
void ObserveFamily(Player const* player, std::uint16_t opcode, std::uint8_t bit,
    std::uint8_t operation, std::int32_t value, std::uint32_t family);
void Closing(Player* player);
}
