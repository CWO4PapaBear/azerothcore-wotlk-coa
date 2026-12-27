#include "CoaLegendaryClasses.h"
#include "Area52FixedPilot.h"
#include "Area52PilotProfiles.h"
#include "Area52BotFeaturedBuild.h"
#include <charconv>
#include "CoaDungeonPool.h"

#include "CoaLegendaryPets.h"
#include "Config.h"
#include "Chat.h"
#include "DBCStores.h"
#include "DatabaseEnv.h"
#include "IWorld.h"
#include "Item.h"
#include "Pet.h"
#include "ItemTemplate.h"
#include "Log.h"
#include "Player.h"
#include "PlayerbotAIConfig.h"
#include "PlayerbotFactory.h"
#include "RandomPlayerbotMgr.h"
#include "StatsCollector.h"
#include "StatsWeightCalculator.h"
#include "Timer.h"
#include "World.h"
#include <algorithm>
#include <map>
#include <mutex>
#include <set>
#include <sstream>
#include <string_view>
#include <unordered_map>

#if __has_include("AscensionFreePick.h") && __has_include("Area52BuildProtocol.h") && \
    __has_include("AscensionMysticEnchantCatalog.h")
#define COA_LEGENDARY_CLASSES 1
#include "Area52BuildProtocol.h"
#include "Area52BuildSelection.h"
#include "AscensionFreePick.h"
#include "AscensionMysticEnchantCatalog.h"
#else
#define COA_LEGENDARY_CLASSES 0
#endif

namespace
{
constexpr uint32 RetryMs = 10 * IN_MILLISECONDS;
constexpr uint32 SlotRetryMs = 60 * IN_MILLISECONDS;
constexpr uint32 SlotTries = 5;

std::map<std::string_view, uint32> const WeaponSubclasses = {
    { "axe", ITEM_SUBCLASS_WEAPON_AXE }, { "axe2", ITEM_SUBCLASS_WEAPON_AXE2 }, { "bow", ITEM_SUBCLASS_WEAPON_BOW },
    { "gun", ITEM_SUBCLASS_WEAPON_GUN }, { "mace", ITEM_SUBCLASS_WEAPON_MACE }, { "mace2", ITEM_SUBCLASS_WEAPON_MACE2 },
    { "polearm", ITEM_SUBCLASS_WEAPON_POLEARM }, { "sword", ITEM_SUBCLASS_WEAPON_SWORD },
    { "sword2", ITEM_SUBCLASS_WEAPON_SWORD2 }, { "staff", ITEM_SUBCLASS_WEAPON_STAFF },
    { "fist", ITEM_SUBCLASS_WEAPON_FIST }, { "dagger", ITEM_SUBCLASS_WEAPON_DAGGER },
    { "thrown", ITEM_SUBCLASS_WEAPON_THROWN }, { "crossbow", ITEM_SUBCLASS_WEAPON_CROSSBOW },
    { "wand", ITEM_SUBCLASS_WEAPON_WAND },
};

std::map<std::string_view, uint32> const ArmorSubclasses = {
    { "cloth", ITEM_SUBCLASS_ARMOR_CLOTH }, { "leather", ITEM_SUBCLASS_ARMOR_LEATHER },
    { "mail", ITEM_SUBCLASS_ARMOR_MAIL }, { "plate", ITEM_SUBCLASS_ARMOR_PLATE },
};

std::map<std::string_view, CoaSpecRole> const Roles = {
    { "tank", CoaSpecRole::Tank }, { "heal", CoaSpecRole::Heal }, { "dps", CoaSpecRole::Dps },
};

std::map<std::string_view, uint8> const Stats = {
    { "agility", STATS_TYPE_AGILITY }, { "strength", STATS_TYPE_STRENGTH }, { "intellect", STATS_TYPE_INTELLECT },
    { "spirit", STATS_TYPE_SPIRIT }, { "stamina", STATS_TYPE_STAMINA }, { "hit", STATS_TYPE_HIT },
    { "crit", STATS_TYPE_CRIT }, { "haste", STATS_TYPE_HASTE }, { "armor", STATS_TYPE_ARMOR },
    { "defense", STATS_TYPE_DEFENSE }, { "dodge", STATS_TYPE_DODGE }, { "parry", STATS_TYPE_PARRY },
    { "block_value", STATS_TYPE_BLOCK_VALUE }, { "block_rating", STATS_TYPE_BLOCK_RATING },
    { "resilience", STATS_TYPE_RESILIENCE }, { "health_regeneration", STATS_TYPE_HEALTH_REGENERATION },
    { "spell_power", STATS_TYPE_SPELL_POWER }, { "spell_penetration", STATS_TYPE_SPELL_PENETRATION },
    { "heal_power", STATS_TYPE_HEAL_POWER }, { "mana_regeneration", STATS_TYPE_MANA_REGENERATION },
    { "attack_power", STATS_TYPE_ATTACK_POWER }, { "armor_penetration", STATS_TYPE_ARMOR_PENETRATION },
    { "expertise", STATS_TYPE_EXPERTISE }, { "melee_dps", STATS_TYPE_MELEE_DPS },
    { "ranged_dps", STATS_TYPE_RANGED_DPS },
};

template <typename Value>
bool Lookup(std::map<std::string_view, Value> const& names, std::string const& name, Value& value,
    std::string const& spec, char const* column)
{
    auto const found = names.find(name);
    if (found == names.end())
    {
        LOG_ERROR("playerbots", "Legendary class '{}': {} '{}' is unknown", spec, column, name);
        return false;
    }
    value = found->second;
    return true;
}

CoaLegendaryClass* FindLoaded(std::vector<CoaLegendaryClass>& classes, std::string const& spec)
{
    auto const found = std::find_if(classes.begin(), classes.end(),
        [&spec](CoaLegendaryClass const& legendaryClass) { return legendaryClass.spec == spec; });
    if (found == classes.end())
    {
        LOG_ERROR("playerbots", "Legendary class '{}' has rows but no playerbots_legendary_class row", spec);
        return nullptr;
    }
    return &*found;
}

std::vector<CoaLegendaryClass> LoadClasses()
{
    std::vector<CoaLegendaryClass> classes;
    QueryResult rows = PlayerbotsDatabase.Query("SELECT `spec`, `name`, `legendary`, `role`, `position`, "
        "`primary_stat`, `combat`, `noncombat`, `chance`, `armor`, `shield`, `weapons`, `pet` "
        "FROM `playerbots_legendary_class` ORDER BY `spec`");
    if (!rows)
    {
        LOG_ERROR("playerbots", "No Area 52 Legendary classes in playerbots_legendary_class: Hero bots get no class");
        return classes;
    }
    do
    {
        Field* field = rows->Fetch();
        CoaLegendaryClass legendaryClass;
        legendaryClass.spec = field[0].Get<std::string>();
        legendaryClass.name = field[1].Get<std::string>();
        legendaryClass.legendary = field[2].Get<uint32>();
        legendaryClass.position = field[4].Get<std::string>();
        legendaryClass.primaryStat = field[5].Get<uint8>();
        legendaryClass.combat = field[6].Get<std::string>();
        legendaryClass.nonCombat = field[7].Get<std::string>();
        legendaryClass.chance = field[8].Get<uint8>();
        legendaryClass.shield = field[10].Get<uint8>() != 0;
        legendaryClass.pet = field[12].Get<uint32>();
        std::string const& spec = legendaryClass.spec;
        bool valid = Lookup(Roles, field[3].Get<std::string>(), legendaryClass.role, spec, "role") &&
            Lookup(ArmorSubclasses, field[9].Get<std::string>(), legendaryClass.heaviestArmor, spec, "armor");
        std::stringstream weapons(field[11].Get<std::string>());
        for (std::string weapon; valid && std::getline(weapons, weapon, ',');)
        {
            uint32 subclass = 0;
            valid = Lookup(WeaponSubclasses, weapon, subclass, spec, "weapon");
            legendaryClass.weapons |= 1u << subclass;
        }
        if (legendaryClass.position != "close" && legendaryClass.position != "ranged")
        {
            LOG_ERROR("playerbots", "Legendary class '{}': position '{}' is neither close nor ranged", spec,
                legendaryClass.position);
            valid = false;
        }
        if (valid)
            classes.push_back(std::move(legendaryClass));
    } while (rows->NextRow());

    if (QueryResult picks = PlayerbotsDatabase.Query(
            "SELECT `spec`, `spell`, `level` FROM `playerbots_legendary_pick` ORDER BY `spec`, `level`, `spell`"))
        do
        {
            Field* field = picks->Fetch();
            if (CoaLegendaryClass* legendaryClass = FindLoaded(classes, field[0].Get<std::string>()))
                legendaryClass->picks.push_back({ field[1].Get<uint32>(), field[2].Get<uint8>() });
        } while (picks->NextRow());

    if (QueryResult enchants = PlayerbotsDatabase.Query(
            "SELECT `spec`, `slot`, `spell` FROM `playerbots_legendary_enchant`"))
        do
        {
            Field* field = enchants->Fetch();
            uint8 const slot = field[1].Get<uint8>();
            if (slot < 1 || slot > 17)
                LOG_ERROR("playerbots", "Legendary class '{}': enchant slot {} is not 1 to 17",
                    field[0].Get<std::string>(), slot);
            else if (CoaLegendaryClass* legendaryClass = FindLoaded(classes, field[0].Get<std::string>()))
                legendaryClass->enchants[slot - 1] = field[2].Get<uint32>();
        } while (enchants->NextRow());

    if (QueryResult weights = PlayerbotsDatabase.Query(
            "SELECT `spec`, `stat`, `weight` FROM `playerbots_legendary_weight`"))
        do
        {
            Field* field = weights->Fetch();
            std::string const spec = field[0].Get<std::string>();
            uint8 stat = 0;
            if (CoaLegendaryClass* legendaryClass = FindLoaded(classes, spec))
                if (Lookup(Stats, field[1].Get<std::string>(), stat, spec, "stat"))
                    legendaryClass->weights.emplace_back(stat, field[2].Get<float>());
        } while (weights->NextRow());

    for (CoaLegendaryClass const& legendaryClass : classes)
        if (!(sPlayerbotAIConfig.area52FixedPilot && Area52PilotProfiles::FindRegistered(legendaryClass.legendary)) &&
            std::find(legendaryClass.enchants.begin(), legendaryClass.enchants.end(), legendaryClass.legendary) ==
            legendaryClass.enchants.end())
            LOG_ERROR("playerbots", "Legendary class '{}': its Legendary {} is in none of its enchant slots",
                legendaryClass.spec, legendaryClass.legendary);
    LOG_INFO("server.loading", ">> Loaded {} Area 52 Legendary classes for the bots", classes.size());
    return classes;
}

std::vector<CoaLegendaryClass> const& LoadedClasses()
{
    static std::vector<CoaLegendaryClass> const classes = LoadClasses();
    return classes;
}

struct LegendaryState
{
    uint32 appliedLevel = 0;
    bool usesFeaturedSlots = false;
    std::array<uint32,17> featuredSlots{};
    uint32 nextTry = 0;
    uint32 nextSlots = 0;
    uint32 slotTries = 0;
    uint32 nextShield = 0;
    std::string failure;
};

std::mutex StatesLock;
std::unordered_map<uint64, LegendaryState> States;

bool Due(uint32 now, uint32 when) { return !when || int32(now - when) >= 0; }

std::string SlotSetting(Player const* player)
{
    PlayerSettingVector const* active = player->FindPlayerSettings("core.area52.mystic.active");
    uint32 const preset = active && !active->empty() ? (*active)[0].value : player->GetActiveSpec();
    return "core.freepick.mystic." + std::to_string(preset);
}

CoaLegendaryClass const* RandomClassFor(Player const* bot)
{
    if (sPlayerbotAIConfig.area52FixedPilot)
    {
        PlayerSettingVector const* roster = bot->FindPlayerSettings(Area52FixedPilot::Setting);
        if (!roster || roster->empty())
            return nullptr;
        auto const* profile = CoaDungeonPool::ProfileFor(bot);
        return profile ? FindCoaLegendaryClass(std::string(profile->spec)) : nullptr;
    }
    uint32 const roll = (bot->GetGUID().GetCounter() * 2654435761u >> 16) % 100;
    uint32 reached = 0;
    for (CoaLegendaryClass const& legendaryClass : LoadedClasses())
    {
        reached += legendaryClass.chance;
        if (roll < reached)
            return &legendaryClass;
    }
    return LoadedClasses().empty() ? nullptr : &LoadedClasses().back();
}

template <typename Hero>
bool HoldsShieldWith(Hero const* bot, ItemTemplate const* main, ItemTemplate const* off)
{
    if constexpr (requires { bot->CanUseTwoHandWithShield(main, off); })
        return bot->CanUseTwoHandWithShield(main, off);
    else
        return false;
}

bool ShieldMissing(Player* bot, CoaLegendaryClass const& legendaryClass)
{
    if (!legendaryClass.shield || !bot->HasAura(legendaryClass.legendary) ||
        bot->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_OFFHAND))
        return false;
    Item* main = bot->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
    return main && main->GetTemplate()->InventoryType == INVTYPE_2HWEAPON;
}

Item* BestBagShield(Player* bot)
{
    Item* main = bot->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
    StatsWeightCalculator calculator(bot);
    Item* best = nullptr;
    float bestScore = -1.0f;
    auto consider = [&](Item* item)
    {
        if (!item || item->GetTemplate()->InventoryType != INVTYPE_SHIELD ||
            !HoldsShieldWith(bot, main->GetTemplate(), item->GetTemplate()))
            return;
        float const score = calculator.CalculateItem(item->GetEntry(), item->GetItemRandomPropertyId());
        if (score > bestScore)
        {
            best = item;
            bestScore = score;
        }
    };
    for (uint8 slot = INVENTORY_SLOT_ITEM_START; slot < INVENTORY_SLOT_ITEM_END; ++slot)
        consider(bot->GetItemByPos(INVENTORY_SLOT_BAG_0, slot));
    for (uint8 bag = INVENTORY_SLOT_BAG_START; bag < INVENTORY_SLOT_BAG_END; ++bag)
        if (Bag* container = bot->GetBagByPos(bag))
            for (uint32 slot = 0; slot < container->GetBagSize(); ++slot)
                consider(container->GetItemByPos(slot));
    return best;
}

void EquipLegendaryShield(Player* bot)
{
    if (Item* shield = BestBagShield(bot))
    {
        uint16 dest;
        if (bot->CanEquipItem(EQUIPMENT_SLOT_OFFHAND, dest, shield, false) == EQUIP_ERR_OK)
        {
            bot->RemoveItem(shield->GetBagSlot(), shield->GetSlot(), true);
            bot->EquipItem(dest, shield, true);
            return;
        }
    }
    if (sRandomPlayerbotMgr.IsRandomBot(bot))
        PlayerbotFactory(bot, bot->GetLevel()).InitEquipment(false, false, EQUIPMENT_SLOT_OFFHAND);
}

bool SlotsMatch(Player const* bot, CoaLegendaryClass const& legendaryClass, LegendaryState const& state)
{
    PlayerSettingVector const* stored = bot->FindPlayerSettings(SlotSetting(bot));
    for (uint32 slot = 0; slot < legendaryClass.enchants.size(); ++slot)
        if ((stored && slot < stored->size() ? (*stored)[slot].value : 0) != (state.usesFeaturedSlots ? state.featuredSlots[slot] : legendaryClass.enchants[slot]))
            return false;
    return true;
}

#if COA_LEGENDARY_CLASSES
// The Free Pick entries each catalog spell belongs to, any rank.
std::unordered_map<uint32, std::vector<uint32>> const& CatalogEntries()
{
    static std::unordered_map<uint32, std::vector<uint32>> const entries = []
    {
        std::unordered_map<uint32, std::vector<uint32>> bySpell;
        AscensionFreePick::Catalog catalog;
        if (AscensionFreePick::LoadCatalog(catalog))
            for (auto const& [id, entry] : catalog.Entries)
                for (uint32 spell : entry.Spells)
                    bySpell[spell].push_back(id);
        return bySpell;
    }();
    return entries;
}

bool GrantedByEnchant(Player const* bot, uint32 spell)
{
    PlayerSettingVector const* owners = bot->FindPlayerSettings("core.freepick.mystic.grant." + std::to_string(spell));
    return owners && owners->size() > 1 &&
        std::any_of(owners->begin() + 1, owners->end(), [](PlayerSetting const& owner) { return owner.value != 0; });
}

// Free Pick spells of entries the bot has not picked: those a trainer or a quest handed it, and those of a class it
// played before. They stayed when it changed class, beside the new picks.
void RemoveUnpickedSpells(Player* bot, CoaLegendaryClass const& legendaryClass)
{
    std::set<uint32> picked;
    for (AscensionFreePick::KnownEntry const& known : AscensionFreePick::KnownEntries(bot))
        picked.insert(known.EntryId);
    std::vector<uint32> unpicked;
    for (auto const& [spell, playerSpell] : bot->GetSpellMap())
    {
        auto const entries = CatalogEntries().find(spell);
        if (playerSpell->State == PLAYERSPELL_REMOVED || entries == CatalogEntries().end() ||
            std::any_of(entries->second.begin(), entries->second.end(),
                [&picked](uint32 entry) { return picked.contains(entry); }) ||
            (legendaryClass.pet && CoaLegendaryPetCommand(spell)) || GrantedByEnchant(bot, spell))
            continue;
        unpicked.push_back(spell);
    }
    for (uint32 spell : unpicked)
        bot->removeSpell(spell, SPEC_MASK_ALL, false);
}

// A bot changing class leaves the pet of the old one, and a random bot takes the gear of the new one.
void LeaveClass(Player* bot, CoaLegendaryClass const& previous, CoaLegendaryClass const& next)
{
    if (Pet* pet = bot->GetPet(); pet && previous.pet && pet->GetEntry() == previous.pet && next.pet != previous.pet)
        bot->RemovePet(pet, PET_SAVE_AS_DELETED);
    if (sRandomPlayerbotMgr.IsRandomBot(bot))
        PlayerbotFactory(bot, bot->GetLevel()).InitEquipment(false);
}

void Quiet(void*, std::string_view) { }
void Finished(void*, bool) { }

void QueueCommand(std::string const& command)
{
    sWorld->QueueCliCommand(new CliCommandHolder(nullptr, command.c_str(), &Quiet, &Finished));
}

// The core puts on no enchant at all while one slotted enchant is invalid (one this server does not connect, or
// more stacks than it allows), and the Legendary with them. The Legendary alone is valid, so it is written
// straight to its slot, which also keeps the class, and every other slot emptied. The rest go through the core's
// "mystic equip" command, which checks each slot as the Mystic Enchant window does: an invalid enchant stays out
// alone.
void EquipSlots(Player* bot, CoaLegendaryClass const& legendaryClass)
{
    std::array<uint32, 17> const& enchants = legendaryClass.enchants;
    std::string const setting = SlotSetting(bot);
    PlayerSettingVector const* stored = bot->FindPlayerSettings(setting);
    auto storedAt = [stored](uint32 slot) { return stored && slot < stored->size() ? (*stored)[slot].value : 0; };

    if (!bot->HasAura(legendaryClass.legendary))
    {
        for (uint32 slot = 0; slot < enchants.size(); ++slot)
        {
            uint32 const wanted = enchants[slot] == legendaryClass.legendary ? enchants[slot] : 0;
            if (storedAt(slot) != wanted || !stored || slot >= stored->size())
                bot->UpdatePlayerSetting(setting, slot, wanted);
        }
        AscensionMysticEnchant::RefreshEquipped(bot);
        stored = bot->FindPlayerSettings(setting);
    }

    std::string const name = bot->GetName();
    for (uint32 slot = 0; slot < enchants.size(); ++slot)
        if (storedAt(slot) != enchants[slot])
            QueueCommand("mystic equip " + std::to_string(slot + 1) + " " + std::to_string(enchants[slot]) + " " +
                name);
}
#endif
}  // namespace

std::span<CoaLegendaryClass const> CoaLegendaryClasses() { return LoadedClasses(); }

// Random bots are created in OnBeforeWorldInitialized, before the core turns Free Pick on in OnStartup, so
// AscensionFreePick::Enabled() is still false then: the bots came out in CoA classes. This reads the settings the
// core decides by (AscensionCompat.cpp, OnStartup), with the core's defaults.
bool CoaHeroBotsWanted()
{
#if COA_LEGENDARY_CLASSES
    return sPlayerbotAIConfig.area52HeroBots && sConfigMgr->GetOption<bool>("CoA.Enable", true) &&
        sConfigMgr->GetOption<std::string>("CoA.ClassModel", "coa") == "hero" &&
        sConfigMgr->GetOption<std::string>("CoA.RealmType", "live") == "live" &&
        !(sConfigMgr->GetOption<uint32>("CoA.GameModeMask", 0) & ~AscensionFreePick::QualityMode);
#else
    return false;
#endif
}

bool CoaHeroHoldsShieldWith(Player const* bot, ItemTemplate const* main, ItemTemplate const* off)
{
    return main && off && HoldsShieldWith(bot, main, off);
}

void CoaFillMysticCollection(uint32 accountId)
{
#if COA_LEGENDARY_CLASSES
    if (std::find(sPlayerbotAIConfig.randomBotAccounts.begin(), sPlayerbotAIConfig.randomBotAccounts.end(), accountId)
        == sPlayerbotAIConfig.randomBotAccounts.end())
        return;
    static std::mutex lock;
    if (!AscensionFreePick::Enabled())
        return;
    std::lock_guard<std::mutex> guard(lock);
    AscensionMysticEnchant::Catalog catalog;
    if (!AscensionMysticEnchant::LoadCatalog(catalog, GetClientDBCPath("MysticEnchant.dbc")) || catalog.BySpell.empty())
        return;
    std::set<uint32> missing;
    for (auto const& [spell, entry] : catalog.BySpell)
        missing.insert(spell);
    if (QueryResult owned = CharacterDatabase.Query(
            "SELECT `spell` FROM `account_freepick_mystic_collection` WHERE `account` = {}", accountId))
    {
        do
            missing.erase(owned->Fetch()[0].Get<uint32>());
        while (owned->NextRow());
    }
    if (missing.empty())
        return;
    std::ostringstream insert;
    insert << "INSERT IGNORE INTO `account_freepick_mystic_collection` (`account`, `spell`) VALUES ";
    bool first = true;
    for (uint32 spell : missing)
    {
        insert << (first ? "" : ",") << '(' << accountId << ',' << spell << ')';
        first = false;
    }
    CharacterDatabase.DirectExecute(insert.str());
#else
    (void)accountId;
#endif
}

bool CoaShieldWaitsForLegendary(Player* bot, ItemTemplate const* proto)
{
    CoaLegendaryClass const* legendaryClass = GetCoaLegendaryClass(bot);
    if (!legendaryClass || !legendaryClass->shield || !proto || proto->InventoryType != INVTYPE_SHIELD ||
        bot->CanUseItem(proto) != EQUIP_ERR_OK)
        return false;
    Item* main = bot->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
    return main && main->GetTemplate()->InventoryType == INVTYPE_2HWEAPON &&
        !HoldsShieldWith(bot, main->GetTemplate(), proto);
}

bool IsCoaHero(Player const* player)
{
#if COA_LEGENDARY_CLASSES
    return player && player->getClass() == CoaHeroClass && AscensionFreePick::Applies(player);
#else
    (void)player;
    return false;
#endif
}

CoaLegendaryClass const* GetCoaLegendaryClass(Player const* player)
{
    if (!IsCoaHero(player))
        return nullptr;

    PlayerSettingVector const* slots = player->FindPlayerSettings(SlotSetting(player));
    if (!slots)
        return nullptr;
    for (auto const& slot : *slots)
        for (CoaLegendaryClass const& legendaryClass : LoadedClasses())
            if (slot.value == legendaryClass.legendary)
                return &legendaryClass;
    return nullptr;
}

CoaLegendaryClass const* FindCoaLegendaryClass(std::string const& spec)
{
    for (CoaLegendaryClass const& legendaryClass : LoadedClasses())
        if (spec == legendaryClass.spec)
            return &legendaryClass;
    return nullptr;
}

CoaFeaturedRevision CurrentCoaFeaturedRevision(unsigned archetype)
{
    // The indexed link is small. Cache it briefly across retries while a bot is preparing.
    static std::mutex lock;
    static std::map<unsigned,std::pair<uint32,CoaFeaturedRevision>> links;
    std::lock_guard<std::mutex> guard(lock);
    auto& [expires,revision] = links[archetype];
    if (Due(getMSTime(),expires))
    {
        revision = {};
        if (auto row = CharacterDatabase.Query(
            "SELECT a.build_id,a.revision FROM area52_build_archetype a JOIN area52_build b ON b.id=a.build_id "
            "AND b.archived=0 WHERE a.archetype_id={}", archetype))
            revision = {row->Fetch()[0].Get<uint64>(),row->Fetch()[1].Get<uint32>()};
        expires = getMSTime()+1000;
    }
    return revision;
}

#if COA_LEGENDARY_CLASSES
namespace
{
std::string PinKey(unsigned archetype) { return "core.area52.bot.featured."+std::to_string(archetype); }

CoaFeaturedRevision SavedRevision(Player const* bot,unsigned archetype)
{
    auto settings=bot->FindPlayerSettings(PinKey(archetype));
    if (!settings || settings->size()<3) return {};
    return {(uint64((*settings)[1].value)<<32) | (*settings)[0].value, (*settings)[2].value};
}

bool ReadPilotPlan(CoaFeaturedRevision revision, uint32 legendary, Area52Build::Entry& plan, std::string& error)
{
    if (!revision.first || !revision.second) { error="no linked Featured revision"; return false; }
    auto row=CharacterDatabase.Query(
        "SELECT JSON_UNQUOTE(JSON_EXTRACT(document,'$.wire')) FROM area52_build_revision "
        "WHERE build_id={} AND revision={} AND category=8 LIMIT 1",revision.first,revision.second);
    if (!row) { error="Featured revision unavailable"; return false; }
    auto wire=row->Fetch()[0].Get<std::string>();
    if (wire.empty() || wire.size()%2 || wire.size()>2*Area52Build::MaxPacketBytes)
    { error="invalid Featured wire length";return false; }
    std::vector<uint8> bytes(wire.size()/2);
    for (size_t i=0;i<bytes.size();++i)
    {
        char const* first=wire.data()+2*i;
        auto read=std::from_chars(first,first+2,bytes[i],16);
        if (read.ec!=std::errc{} || read.ptr!=first+2) { error="invalid Featured wire encoding";return false; }
    }
    if (!Area52Build::Decode(bytes,plan) || plan.Id!=std::to_string(revision.first) ||
        plan.Category!=8 || plan.Class!=CoaHeroClass || plan.Spells.empty())
    { error="invalid Featured identity, class, category or selections";return false; }
    unsigned copies=0;
    for (auto const& enchant:plan.Enchants)
        if (enchant.Id==legendary) copies+=enchant.Stacks;
    if (copies!=1) { error="Featured revision must contain its registered Legendary exactly once";return false; }
    return true;
}

bool ValidatePilotPlan(Player* bot, CoaLegendaryClass const& build, CoaFeaturedRevision revision,
    Area52Build::Entry& plan, std::vector<AscensionFreePick::KnownEntry>& wanted,std::string& error)
{
    plan={};wanted.clear();
    if (!ReadPilotPlan(revision,build.legendary,plan,error)) return false;
    auto result=AscensionFreePick::PlanSelection(bot,plan,wanted);
    if (!result) { error=std::string(result.Status)+" "+result.Learn;return false; }
    if (!AscensionMysticEnchant::CanApplyDraftEnchants(bot,plan.Enchants))
    { error="enchant loadout rejected by Area 52 slot, stack or connection rules"; return false; }
    return true;
}
}
#endif

bool PartyBotNeedsProgress(Player const* bot,uint32 leaderLevel)
{
    if (!bot || bot->GetLevel()>leaderLevel) return false;

    std::lock_guard<std::mutex> guard(StatesLock);
    auto it=States.find(bot->GetGUID().GetRawValue());
    return it!=States.end() && it->second.usesFeaturedSlots &&
        (bot->GetLevel()<leaderLevel || it->second.appliedLevel!=leaderLevel);
}

bool AdvanceCoaPartyBot(Player* bot, uint32 level, std::string& error)
{
#if COA_LEGENDARY_CLASSES
    auto profile=CoaDungeonPool::ProfileFor(bot);
    auto group=bot ? bot->GetGroup() : nullptr;
    if (!profile || !group || !CoaDungeonPool::IsPilot(bot) || level<bot->GetLevel() ||
        level>sWorld->getIntConfig(CONFIG_MAX_PLAYER_LEVEL)) return false;

    Area52Build::Entry plan;
    if (!ReadPilotPlan(SavedRevision(bot,profile->archetype),profile->legendary,plan,error))
        return false;
    static AscensionFreePick::Catalog catalog; // World update thread; retain the successfully loaded static DBC data.
    if (catalog.Entries.empty())
    {
        AscensionFreePick::Catalog loaded;
        if (!AscensionFreePick::LoadCatalog(loaded)) {error="Free Pick catalog unavailable";return false;}
        catalog=std::move(loaded);
    }
    std::vector<AscensionFreePick::KnownEntry> wanted;
    auto planned=Area52Build::Select(catalog,plan,level,wanted,AscensionFreePick::KnownEntries(bot));
    if (!planned) {error=std::string(planned.Status)+" "+planned.Learn;return false;}
    if (bot->GetLevel()<level) bot->GiveLevel(level);
    if (bot->GetLevel()!=level) {error="level change declined";return false;}
    auto applied=AscensionFreePick::Apply(bot,wanted,false);
    if (!applied)
    {
        // The existing level-restoration path retries the pinned build on a subsequent safe update.
        error=std::string(applied.Status)+" "+applied.Learn;
        return false;
    }
    auto build=FindCoaLegendaryClass(std::string(profile->spec));
    if (build) RemoveUnpickedSpells(bot,*build);
    {
        std::lock_guard<std::mutex> guard(StatesLock);
        auto& state=States[bot->GetGUID().GetRawValue()];
        if (state.usesFeaturedSlots) state.appliedLevel=level;
    }
    bot->SaveToDB(false,false);
    return true;
#else
    error="Free Pick unavailable";return false;
#endif
}
bool ApplyCoaFeaturedRevision(Player* bot, CoaLegendaryClass const& build, CoaFeaturedRevision revision,std::string& error)
{
#if COA_LEGENDARY_CLASSES
    if (!CoaDungeonPool::IsPilot(bot) || RandomClassFor(bot)!=&build) {error="pilot assignment mismatch";return false;}
    if (!AscensionMysticEnchant::DraftEquipmentReady(bot)) {error="bot enchant state still loading";return false;}
    auto profile=Area52PilotProfiles::Find(build.legendary);
    if (!profile) {error="profile not registered";return false;}
    auto saved=SavedRevision(bot,profile->archetype);
    Area52Build::Entry plan;
    std::vector<AscensionFreePick::KnownEntry> wanted;
    if (!ValidatePilotPlan(bot,build,revision,plan,wanted,error))
    {
        // Worldserver log is available to GMs investigating a failed recruitment.
        static std::mutex reportLock;
        static std::map<std::pair<unsigned,unsigned>,std::pair<CoaFeaturedRevision,std::string>> reported;
        {
            std::lock_guard<std::mutex> guard(reportLock);
            auto& last=reported[{profile->archetype,bot->GetLevel()}];
            auto issue=std::make_pair(revision,error);
            if (last!=issue)
            {
                LOG_ERROR("playerbots","Featured {} build {} revision {} at level {}: {} (last accepted {}:{})",
                    build.name,revision.first,revision.second,bot->GetLevel(),error,saved.first,saved.second);
                std::ostringstream notice;
                notice << "Bot " << build.name << ", Featured build " << revision.first
                       << " revision " << revision.second << ", level " << unsigned(bot->GetLevel()) << ": " << error;
                ChatHandler(bot->GetSession()).SendGlobalGMSysMessage(notice.str().c_str());
                last=issue;
            }
        }
        if (!saved.first || saved==revision || !ValidatePilotPlan(bot,build,saved,plan,wanted,error)) return false;
        revision=saved;
    }
    auto previous=GetCoaLegendaryClass(bot);
    auto priorSelection=AscensionFreePick::KnownEntries(bot);
    auto applied=AscensionFreePick::Apply(bot,wanted,false);
    if (!applied) {error=std::string(applied.Status)+" "+applied.Learn;return false;}
    std::vector<Area52Build::Enchant> priorEnchants;
    if (auto previousSlots=bot->FindPlayerSettings(SlotSetting(bot)))
        for(size_t i=0;i<17 && i<previousSlots->size();++i)
            if (auto id=(*previousSlots)[i].value)
            {
                auto entry=std::find_if(priorEnchants.begin(),priorEnchants.end(),
                    [id](auto const& enchant){return enchant.Id==id;});
                if (entry==priorEnchants.end())
                {
                    Area52Build::Enchant enchant;
                    enchant.Id=id;enchant.Stacks=1;priorEnchants.push_back(enchant);
                }
                else ++entry->Stacks;
            }
    if (!AscensionMysticEnchant::ApplyDraftEnchants(bot,plan.Enchants))
    {
        auto restored=AscensionFreePick::Apply(bot,priorSelection,false);
        error=restored ? "could not apply validated Featured enchants; previous picks restored" :
            "Featured enchant apply and previous pick restoration failed";
        return false;
    }

    auto slots=bot->FindPlayerSettings(SlotSetting(bot));

    std::multiset<uint32> expected,actual;
    for(auto const& enchant:plan.Enchants)
        for(unsigned i=0;i<enchant.Stacks;++i) expected.insert(enchant.Id);
    for(unsigned i=0;slots && i<17 && i<slots->size();++i)
        if ((*slots)[i].value) actual.insert((*slots)[i].value);
    if (!slots || !bot->HasAura(build.legendary) || actual!=expected)
    {
        bool restoredSlots=AscensionMysticEnchant::ApplyDraftEnchants(bot,priorEnchants);
        auto restoredPicks=AscensionFreePick::Apply(bot,priorSelection,false);
        error=restoredSlots && restoredPicks ? "Featured effect readback failed; previous build restored" :
            "Featured effect readback failed; previous build restoration incomplete";
        return false;
    }
    RemoveUnpickedSpells(bot,build);
    if (previous && previous!=&build) LeaveClass(bot,*previous,build);
    if (revision!=saved)
    {
        auto key=PinKey(profile->archetype);
        bot->UpdatePlayerSetting(key,0,uint32(revision.first));
        bot->UpdatePlayerSetting(key,1,uint32(revision.first>>32));
        bot->UpdatePlayerSetting(key,2,revision.second);
    }
    std::lock_guard<std::mutex> guard(StatesLock);
    auto& state=States[bot->GetGUID().GetRawValue()];
    state.appliedLevel=bot->GetLevel();state.usesFeaturedSlots=true;
    for(size_t i=0;i<state.featuredSlots.size();++i)
        state.featuredSlots[i]=i<slots->size()?(*slots)[i].value:0;
    error.clear();
    return true;
#else
    error="Free Pick unavailable";return false;
#endif
}
bool ApplyCoaLegendaryClass(Player* bot, CoaLegendaryClass const& legendaryClass, std::string& error)
{
#if COA_LEGENDARY_CLASSES
    if (!IsCoaHero(bot))
    {
        error = "I am not a Freepick Hero.";
        return false;
    }

    if (sPlayerbotAIConfig.area52FixedPilot &&
        (!sRandomPlayerbotMgr.IsRandomBot(bot) || RandomClassFor(bot) != &legendaryClass))
    {
        error = "This pilot bot keeps its assigned roster role.";
        return false;
    }

    if (CoaDungeonPool::IsPilot(bot))
    {
        auto profile=Area52PilotProfiles::Find(legendaryClass.legendary);
        if (!profile) return false;
        auto revision=SavedRevision(bot,profile->archetype);
        if (!revision.first)
        {
            if (bot->GetGroup() || bot->IsInCombat() || bot->duel || bot->FindMap()->Instanceable())
            {error="awaiting idle preparation";return false;}
            revision=CurrentCoaFeaturedRevision(profile->archetype);
        }
        return ApplyCoaFeaturedRevision(bot,legendaryClass,revision,error);
    }
    CoaLegendaryClass const* previous = GetCoaLegendaryClass(bot);
    Area52Build::Entry plan;
    plan.PrimaryStat = legendaryClass.primaryStat;
    for (CoaLegendaryPick const& pick : legendaryClass.picks)
        if (CatalogEntries().contains(pick.spell))
        {
            Area52Build::Spell spell;
            spell.Id = pick.spell;
            spell.Level = pick.level;
            plan.Spells.push_back(spell);
        }

    std::vector<AscensionFreePick::KnownEntry> wanted;
    AscensionFreePick::Result const planned = AscensionFreePick::PlanSelection(bot, plan, wanted);
    if (!planned)
    {
        error = std::string(planned.Status) + " " + planned.Learn;
        return false;
    }
    AscensionFreePick::Result const applied = AscensionFreePick::Apply(bot, wanted, false);
    if (!applied)
    {
        error = std::string(applied.Status) + " " + applied.Learn;
        return false;
    }

    EquipSlots(bot, legendaryClass);
    RemoveUnpickedSpells(bot, legendaryClass);
    if (previous && previous != &legendaryClass)
        LeaveClass(bot, *previous, legendaryClass);

    {
        std::lock_guard<std::mutex> guard(StatesLock);
        LegendaryState& state = States[bot->GetGUID().GetRawValue()];
        state.appliedLevel = bot->GetLevel();
        state.nextSlots = getMSTime() + SlotRetryMs;
        state.slotTries = 0;
    }
    return true;
#else
    (void)bot;
    (void)legendaryClass;
    error = "This server has no Free Pick.";
    return false;
#endif
}

void EnsureCoaLegendaryClass(Player* bot)
{
    if (!IsCoaHero(bot) || !bot->IsInWorld())
        return;

    CoaLegendaryClass const* legendaryClass = GetCoaLegendaryClass(bot);
    if (!legendaryClass)
    {
        if (!sRandomPlayerbotMgr.IsRandomBot(bot))
            return;
        legendaryClass = RandomClassFor(bot);
        if (!legendaryClass)
            return;
    }

    uint32 const now = getMSTime();
    bool equipShield = false;
    bool equipSlots = false;
    {
        std::lock_guard<std::mutex> guard(StatesLock);
        LegendaryState& state = States[bot->GetGUID().GetRawValue()];
        if (state.appliedLevel == bot->GetLevel() && bot->HasAura(legendaryClass->legendary))
        {
            // The "mystic equip" commands of an apply made before the core had loaded the collection were refused:
            // the slots are asked for again a few times.
            if (!SlotsMatch(bot, *legendaryClass,state) && state.slotTries < SlotTries && Due(now, state.nextSlots))
            {
                state.nextSlots = now + SlotRetryMs;
                ++state.slotTries;
                equipSlots = true;
            }
            if (ShieldMissing(bot, *legendaryClass) && Due(now, state.nextShield))
            {
                state.nextShield = now + SlotRetryMs;
                equipShield = true;
            }
            if (!equipSlots && !equipShield)
                return;
        }
        else if (!Due(now, state.nextTry))
            return;
        else
            state.nextTry = now + RetryMs;
    }
    if (equipSlots || equipShield)
    {
#if COA_LEGENDARY_CLASSES
        if (equipSlots && CoaDungeonPool::IsPilot(bot))
        {
            std::string error;
            ApplyCoaLegendaryClass(bot,*legendaryClass,error);
        }
        else if (equipSlots) EquipSlots(bot,*legendaryClass);
#endif
        if (equipShield)
            EquipLegendaryShield(bot);
        return;
    }

    std::string error;
    bool const applied = ApplyCoaLegendaryClass(bot, *legendaryClass, error);
    bool report = false;
    {
        std::lock_guard<std::mutex> guard(StatesLock);
        std::string& failure = States[bot->GetGUID().GetRawValue()].failure;
        report = !applied && failure != error;
        failure = applied ? std::string() : error;
    }
    if (report)
        LOG_INFO("playerbots", "{} (level {}) could not take its {} picks: {}", bot->GetName(), bot->GetLevel(),
            legendaryClass->name, error);
}

bool CoaLegendaryClassReady(Player* bot)
{
    auto const* build = GetCoaLegendaryClass(bot);
    if (!IsCoaHero(bot) || !build)
        return false;
    std::lock_guard<std::mutex> guard(StatesLock);
    auto found = States.find(bot->GetGUID().GetRawValue());
    return found != States.end() && found->second.appliedLevel == bot->GetLevel() &&
        bot->HasAura(build->legendary) && SlotsMatch(bot, *build,found->second) && !ShieldMissing(bot, *build);
}

bool CoaLegendaryClassUnready(Player* bot)
{
    if (!IsCoaHero(bot))
        return false;

    CoaLegendaryClass const* legendaryClass = GetCoaLegendaryClass(bot);
    if (!legendaryClass)
        return sRandomPlayerbotMgr.IsRandomBot(bot);

    std::lock_guard<std::mutex> guard(StatesLock);
    auto const found = States.find(bot->GetGUID().GetRawValue());
    if (found == States.end())
        return true;
    uint32 const now = getMSTime();
    LegendaryState const& state = found->second;
    if (state.appliedLevel == bot->GetLevel() && bot->HasAura(legendaryClass->legendary))
        return (ShieldMissing(bot, *legendaryClass) && Due(now, state.nextShield)) ||
            (state.slotTries < SlotTries && Due(now, state.nextSlots) && !SlotsMatch(bot, *legendaryClass,state));
    return Due(now, state.nextTry);
}

std::string CoaLegendaryClassList(Player const* bot)
{
    CoaLegendaryClass const* current = GetCoaLegendaryClass(bot);
    std::ostringstream out;
    out << "Legendary classes (talents spec <name>):";
    for (CoaLegendaryClass const& legendaryClass : LoadedClasses())
    {
        char const* role = legendaryClass.role == CoaSpecRole::Tank ? "tank" :
            legendaryClass.role == CoaSpecRole::Heal ? "healer" : "damage";
        out << (&legendaryClass == current ? "\n> " : "\n  ") << legendaryClass.spec << " - "
            << legendaryClass.name << ", " << role << ", " << legendaryClass.position;
    }
    return out.str();
}
