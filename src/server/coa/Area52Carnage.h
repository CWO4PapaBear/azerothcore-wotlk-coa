#pragma once
#include <array>
#include <cstdint>
class AuraEffect;
class Player;
class Spell;
class SpellInfo;
class Unit;
namespace Area52Carnage
{
inline constexpr std::uint32_t Enchant = 986008;
inline constexpr std::uint32_t Transform = 986009;
inline constexpr std::uint32_t Pulse = 986010;
inline constexpr std::uint32_t Blood = 986021;
inline constexpr std::uint32_t Heal = 986022;
inline constexpr std::uint32_t Taste = 60503;
inline constexpr std::array<std::uint32_t,10> Rend{{772,6546,6547,6548,11572,11573,11574,25208,46845,47465}};
bool Equipped(Player* player);
bool Relevant(std::uint32_t spell);
bool Active(Player* player);
void Clear(Player* player);
void NormalizeAction(Player* player, std::uint32_t& action);
void Synchronize(Player* player);
void AddBlood(Player* player);
void Before(Spell* spell, Unit* caster, SpellInfo const* info);
void Hit(Spell* spell, Unit* target, std::uint8_t miss, std::uint32_t damage);
void Tick(Unit* target, Unit* attacker, std::uint32_t damage, SpellInfo const* info);
bool CanHeal(Player* player, Unit* attacker, std::uint32_t damage);
void HealBlood(Player* player);
bool Ready();
}
