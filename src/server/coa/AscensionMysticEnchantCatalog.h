/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef ASCENSION_MYSTIC_ENCHANT_CATALOG_H
#define ASCENSION_MYSTIC_ENCHANT_CATALOG_H

#include <array>
#include <cstdint>
#include <map>
#include <optional>
#include <set>
#include <string>
#include <vector>

class Player;
namespace Area52Build { struct Enchant; }

class Unit;
class Spell;
class Aura;

namespace AscensionMysticEnchant
{
struct Entry
{
    std::uint32_t Id = 0;
    std::uint32_t Spell = 0;
    std::uint32_t Item = 0;
    std::uint32_t Level = 0;
    std::uint32_t Quality = 0;
    bool Worldforged = false;
    std::array<std::uint32_t, 3> Classes{};
    std::array<std::uint32_t, 3> Tabs{};
    std::array<std::uint32_t, 3> AbilityInvestment{};
    std::array<std::uint32_t, 3> TalentInvestment{};
};
struct Catalog
{
    std::map<std::uint32_t, Entry> BySpell;
    std::map<std::uint32_t, std::uint32_t> ByItem;
};
bool LoadCatalog(Catalog& catalog, std::string const& path);
struct SpellNode
{
    bool Supported = false;
    std::set<std::uint32_t> Dependencies;
};
bool ResolveNative(std::uint32_t spell, std::map<std::uint32_t, SpellNode> const& spells);
bool CollectionLoaded(Player* player);
void RefreshEquipped(Player* player);
bool DraftEquipmentReady(Player* player);
bool ValidFeaturedEnchantLayout(std::vector<Area52Build::Enchant> const& enchants);
bool CanApplyDraftEnchants(Player* player, std::vector<Area52Build::Enchant> const& enchants);
bool ApplyDraftEnchants(Player* player, std::vector<Area52Build::Enchant> const& enchants);
bool ClearDraftEnchants(Player* player);
bool ReleaseDraftEnchants(Player* player, std::uint64_t build, std::uint32_t revision);
bool GrantDraftReward(Player* player, std::uint64_t build, std::uint32_t revision,
    std::vector<Area52Build::Enchant> const& enchants);
bool DefiasGrapeShotEligible(Player* player, std::uint32_t spellId);
bool DefiasPistolProcEligible(Player* player, std::uint32_t spellId);
std::int32_t DefiasGlobalCooldownDelta(Player* player, std::uint32_t spell);
void RefreshEpicReplacements(Player* player);
bool HasGlacialLight(Unit const* target);
void ConsumeGlacialLightFingersForCast(Spell* spell);
bool GrantsActive(Player const* player, std::uint32_t enchant);
bool BeastAndBladePet(Unit const* unit);
void BeastAndBladeComboSpent(Spell* spell, std::uint32_t points);
void BeastAndBladeCaptureAura(Spell* spell, Aura* aura);
std::uint32_t BeastAndBladePeriodicBonus(Aura const* aura, Unit const* target, std::uint32_t damage);
void BeastAndBladePeriodicHit(Aura const* aura, Unit* caster, std::uint32_t damage);
void SetGrantedSpell(Player* player, std::uint32_t enchant, std::uint32_t spell, bool enabled, bool announce = true);
using Slots = std::array<std::uint32_t, 17>;

struct BuildEnchantQuote
{
    Slots Before{};
    Slots After{};
    std::set<std::uint32_t> Missing;
    std::set<std::uint32_t> Deferred;
    std::uint64_t Money = 0;
    std::uint32_t Marks = 0;
    std::uint32_t Level = 0;
    std::uint32_t Spec = 0;
    std::uint32_t Preset = 0;
    bool Altar = false;
    bool operator==(BuildEnchantQuote const&) const = default;
};
std::optional<BuildEnchantQuote> QuoteBuildEnchants(Player* player,
    std::vector<Area52Build::Enchant> const& enchants);
bool ApplyBuildEnchants(Player* player, std::vector<Area52Build::Enchant> const& enchants,
    BuildEnchantQuote const& expected);

bool ArrangeSlots(Catalog const& catalog, Slots& slots);
bool IsRemovalOnly(Slots const& before, Slots const& wanted);
bool ValidateSlots(Catalog const& catalog, Slots const& slots, std::uint32_t level,
    std::set<std::uint32_t> const& owned, std::map<std::uint32_t, std::uint32_t> const& stackLimits);
}

#endif
