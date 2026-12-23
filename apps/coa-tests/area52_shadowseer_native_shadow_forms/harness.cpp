#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <string>
#include <string_view>
#include <vector>
using uint32 = std::uint32_t;
using int32 = std::int32_t;
using uint64 = std::uint64_t;
using SpellCastResult = int;
constexpr int SPELL_CAST_OK = 0, SPELL_FAILED_NOT_SHAPESHIFT = 1, SPELL_FAILED_ONLY_SHAPESHIFT = 2;
constexpr int LOCALE_enUS = 0, MAX_SPELL_REAGENTS = 8, MAX_ITEM_PROTO_SPELLS = 5;
@CONSTANTS@
#define LOG_ERROR(...)
struct SpellShapeshiftFormEntry { uint32 flags1 = 0; };
struct ShapeStore
{
    SpellShapeshiftFormEntry row;
    SpellShapeshiftFormEntry const* LookupEntry(uint32) const { return &row; }
} sSpellShapeshiftFormStore;
uint32 GetTalentSpellCost(uint32) { return 0; }
struct SpellInfo
{
    uint32 Id = 0, Attributes = 0, AttributesEx2 = 0;
    uint64 Stances = 0, StancesNot = 0;
    std::array<int32, 8> Reagent{};
    std::array<uint32, 8> ReagentCount{};
    std::array<char const*, 1> SpellName{{""}};
    struct Effect { uint32 Effect = 0; };
    std::array<Effect, 3> Effects{};
    bool HasEffect(uint32) const { return false; }
    bool HasAura(uint32) const { return false; }
    bool IsPassive() const { return Attributes & SPELL_ATTR0_PASSIVE; }
    bool HasAttribute(uint32 flag) const { return Attributes & flag; }
    SpellCastResult CheckShapeshift(uint32) const;
};
@SHAPE@
struct ItemTemplate
{
    uint32 ItemId = 0, flags = 0;
    struct ItemSpell { int32 SpellCharges = 0; };
    std::array<ItemSpell, 5> Spells{};
    bool HasFlag(uint32 flag) const { return flags & flag; }
};
struct Item
{
    ItemTemplate proto;
    ItemTemplate const* GetTemplate() const { return &proto; }
    int32 GetSpellCharges(int) const { return 1; }
};
struct Session { bool kicked = false; void KickPlayer(char const*) { kicked = true; } };
struct Player
{
    bool player = true, noCost = false, recovery = false;
    Session session;
    uint32 quests = 0;
    std::map<uint32, uint32> removed;
    bool IsPlayer() const { return player; }
    Player* ToPlayer() { return this; }
    bool CanNoReagentCast(SpellInfo const*) const { return noCost; }
    void DestroyItemCount(uint32 id, uint32 count, bool) { removed[id] += count; }
    void RequireWalletRecovery() { recovery = true; }
    Session* GetSession() { return &session; }
    void ItemRemovedQuestCheck(uint32, uint32) { ++quests; }
};
namespace Area52::Wallet
{
    struct Mutation { uint32 Currency, Debit, Credit; };
    enum class QueueResult { Queued };
    uint32 calls = 0;
    bool UsesSharedCurrency(Player&, uint32) { return false; }
    QueueResult QueueCurrencies(Player&, std::vector<Mutation> const&) { ++calls; return QueueResult::Queued; }
    bool HoldPending(Player&) { ++calls; return true; }
    void ReleasePending(Player&) { ++calls; }
    bool FlushPending(Player&) { ++calls; return true; }
}
struct Guid { void Clear() { } };
struct Targets
{
    uint32 entry = 0;
    uint32 GetItemTargetEntry() const { return entry; }
    void SetItemTarget(Item*) { entry = 0; }
};
struct Spell
{
    Player* m_caster = nullptr;
    SpellInfo const* m_spellInfo = nullptr;
    Item* m_CastItem = nullptr;
    Guid m_castItemGUID;
    Targets m_targets;
    bool TakeReagents();
};
@TAKE@
int main()
{
@ROWS@
@FORMS@
    SpellInfo info; info.Reagent[0] = 1234; info.ReagentCount[0] = 2;
    Player player; Spell cast; cast.m_caster = &player; cast.m_spellInfo = &info;
    assert(cast.TakeReagents() && player.removed.at(1234) == 2);
    player.removed.clear(); player.noCost = true;
    assert(cast.TakeReagents() && player.removed.empty());
    player.noCost = false; player.player = false;
    assert(cast.TakeReagents() && player.removed.empty());
}
