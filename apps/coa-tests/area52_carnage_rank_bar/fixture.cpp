
#include "Area52Carnage.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>
using uint8 = std::uint8_t;
using uint16 = std::uint16_t;
using uint32 = std::uint32_t;
constexpr unsigned PLAYERSPELL_NEW = 2, PLAYERSPELL_TEMPORARY = 4, PLAYERSPELL_REMOVED = 3, SPEC_MASK_ALL = 3;
constexpr unsigned FORM_BEAR = 5, FORM_DIREBEAR = 8, MAX_ACTION_BUTTONS = 120, ACTION_BUTTON_SPELL = 0;
constexpr unsigned SMSG_LEARNED_SPELL = 1, SMSG_REMOVED_SPELL = 2, SMSG_SUPERCEDED_SPELL = 3;
struct WorldPacket
{
    unsigned opcode;
    std::vector<unsigned> values;
    WorldPacket(unsigned code, unsigned) : opcode(code) { }
    template<class T> WorldPacket& operator<<(T value) { values.push_back(unsigned(value)); return *this; }
};
struct SpellInfo
{
    unsigned Id = 0, SpellLevel = 1, rank = 0;
    SpellInfo* next = nullptr;
    bool IsStackableWithRanks() const { return false; }
    bool IsRanked() const { return rank != 0; }
    unsigned GetRank() const { return rank; }
    SpellInfo const* GetNextRankSpell() const { return next; }
};
struct Manager
{
    std::map<unsigned, SpellInfo> rows;
    std::map<unsigned, unsigned> roots;
    SpellInfo const* GetSpellInfo(unsigned id) const
    {
        auto found = rows.find(id);
        return found == rows.end() ? nullptr : &found->second;
    }
    unsigned GetFirstSpellInChain(unsigned id) const { return roots.contains(id) ? roots.at(id) : id; }
    unsigned GetNextSpellInChain(unsigned id) const
    {
        auto info = GetSpellInfo(id);
        return info && info->next ? info->next->Id : 0;
    }
} manager;
Manager* sSpellMgr = &manager;
struct PlayerSpell { unsigned State = PLAYERSPELL_NEW; bool Active = true; };
using PlayerSpellMap = std::map<unsigned, std::shared_ptr<PlayerSpell>>;
struct ActionButton
{
    unsigned action, type;
    unsigned GetAction() const { return action; }
    unsigned GetType() const { return type; }
};
struct Slot { unsigned value = 0; };
struct Guid { bool IsEmpty() const { return true; } };
struct Aura { };
class Player;
struct Session
{
    Player* owner;
    bool PlayerLogout() const { return false; }
    void SendPacket(WorldPacket const* packet);
};
class Player
{
public:
    bool area = true, world = true, alive = true, authorized = true, loaded = true;
    unsigned level = 1, form = FORM_BEAR;
    PlayerSpellMap m_spells;
    std::map<unsigned, unsigned> m_temporarySpellReplacements;
    std::map<unsigned, unsigned> m_temporarySpellReplacementOrigins;
    std::map<unsigned, unsigned> m_temporarySpellReplacementKeepsCast;
    std::map<std::string, std::vector<Slot>> settings;
    std::map<unsigned, ActionButton> actions;
    std::map<unsigned, unsigned> clientActions;
    std::vector<WorldPacket> packets;
    std::set<unsigned> auras{Area52Carnage::Enchant};
    Session session{this};
    bool HasSpell(unsigned id) const { return m_spells.contains(id); }
    bool HasActiveSpell(unsigned id) const { return HasSpell(id) && m_spells.at(id)->Active; }
    auto& GetSpellMap() { return m_spells; }
    unsigned GetGUID() const { return 1; }
    bool IsInWorld() const { return world; }
    bool IsAlive() const { return alive; }
    unsigned GetShapeshiftForm() const { return form; }
    Guid GetCharmerGUID() const { return {}; }
    unsigned GetLevel() const { return level; }
    bool isBeingLoaded() const { return false; }
    bool IsUnlearnNeededForSpell(unsigned) const { return false; }
    void SendUnlearnSpells() { }
    Session* GetSession() { return &session; }
    Aura* GetAura(unsigned id, unsigned) { static Aura aura; return auras.contains(id) ? &aura : nullptr; }
    void RemoveAurasDueToSpell(unsigned id, unsigned) { auras.erase(id); }
    auto const* FindPlayerSettings(std::string const& key) const
    {
        auto found = settings.find(key);
        return found == settings.end() ? nullptr : &found->second;
    }
    void UpdatePlayerSetting(std::string const& key, unsigned index, unsigned value)
    {
        auto& slots = settings[key];
        if (slots.size() <= index) slots.resize(index + 1);
        slots[index].value = value;
    }
    ActionButton const* GetActionButton(unsigned button) const
    {
        auto found = actions.find(button);
        return found == actions.end() ? nullptr : &found->second;
    }
    ActionButton const* addActionButton(unsigned button, unsigned spell, unsigned type)
    {
        assert(type != ACTION_BUTTON_SPELL || HasActiveSpell(spell));
        actions.insert_or_assign(button, ActionButton{spell, type});
        return GetActionButton(button);
    }
    void removeActionButton(unsigned button) { actions.erase(button); }
    void SendActionButtons(unsigned) { SendInitialActionButtons(); }
    std::set<uint32> m_temporarySpellReplacementServerOnly;
    uint32 GetClientShownSupersededSpell(uint32) const;
    void SendInitialActionButtons()
    {
        clientActions.clear();
        for (auto const& [button, action] : actions)
            clientActions[button] = action.action;
    }
    void SendDirectMessage(WorldPacket const* packet) { session.SendPacket(packet); }
    bool _addSpell(unsigned id, unsigned, bool, bool)
    {
        if (!sSpellMgr->GetSpellInfo(id)) return false;
        m_spells[id] = std::make_shared<PlayerSpell>();
        return true;
    }
    bool addSpell(uint32 spellId, uint8 addSpecMask, bool updateActive, bool temporary = false, bool learnFromSkill = false, bool announce = true);
    void learnSpell(unsigned id, bool temporary, bool learnFromSkill, bool announce = true);
    void removeSpell(unsigned id, uint8 mask, bool temporary);
    void SendLearnPacket(uint32 spellId, bool learn, bool keepActionButtons = false);
    void SetTemporarySpellReplacement(uint32 original, uint32 replacement, bool redirect = true);
    uint32 GetRegisteredTemporarySpellReplacement(uint32 original) const;
    uint32 GetTemporarySpellReplacement(uint32 original) const;
};
void Session::SendPacket(WorldPacket const* packet)
{
    owner->packets.push_back(*packet);
    if (packet->opcode == SMSG_SUPERCEDED_SPELL)
        for (auto& [button, action] : owner->clientActions)
            if (action == packet->values.at(0)) action = packet->values.at(1);
    if (packet->opcode == SMSG_REMOVED_SPELL && packet->values.size() == 1)
        for (auto it = owner->clientActions.begin(); it != owner->clientActions.end();)
            if (it->second == packet->values[0]) it = owner->clientActions.erase(it); else ++it;
}
struct Scripts
{
    void OnPlayerTemporarySpellRemoveNotice(Player*, unsigned, bool) { }
    void OnPlayerTemporarySpellReplacementNotice(Player*, unsigned, unsigned, bool) { }
} scripts;
Scripts* sScriptMgr = &scripts;
namespace AscensionDisplayPatch { void ResendSkillLineAbilityRows(Player*, unsigned) { } }
namespace AscensionFreePick
{
bool Applies(Player const* player) { return player && player->area; }
struct SpellLearningScope { SpellLearningScope(Player*, std::set<unsigned> const&) { } };
}
namespace AscensionMysticEnchant
{
bool Applies(Player const* player) { return player && player->area; }
bool CollectionLoaded(Player* player) { return player->loaded; }
bool GrantsActive(Player* player, unsigned) { return player->authorized; }
void SetGrantedSpell(Player*, uint32, uint32, bool, bool = true);
@GRANT@
}
constexpr uint32 SPELL_RANGER_SKULLPIERCER_RANK_1 = 802036;
@PLAYER@
namespace Area52Carnage
{
@CARNAGE@
}
void Player::learnSpell(unsigned id, bool temporary, bool learnFromSkill, bool announce)
{
    bool const known = HasSpell(id);
    bool const added = addSpell(id, SPEC_MASK_ALL, true, temporary, learnFromSkill);
    if ((added || (!known && HasSpell(id))) && Area52Carnage::Relevant(id))
        Area52Carnage::Synchronize(this);
    if (added && announce) SendLearnPacket(id, true);
}
void Player::removeSpell(unsigned spell_id, uint8 removeSpecMask, bool onlyTemporary)
{
    if (!HasSpell(spell_id)) return;
    if (unsigned next = sSpellMgr->GetNextSpellInChain(spell_id))
        removeSpell(next, removeSpecMask, onlyTemporary);
    m_spells.erase(spell_id);
    SendLearnPacket(spell_id, false, false);
@CLEANUP@
}
int main()
{
    using namespace Area52Carnage;
    unsigned const levels[] = {1,10,20,30,40,50,60,68,71,76};
    for (unsigned index = 0; index < Rend.size(); ++index)
    {
        manager.rows[Rend[index]] = {Rend[index], levels[index], index + 1};
        manager.rows[986011 + index] = {986011 + index, levels[index], index + 1};
        manager.roots[Rend[index]] = 772;
        manager.roots[986011 + index] = 986011;
    }
    for (unsigned index = 0; index + 1 < Rend.size(); ++index)
    {
        manager.rows[Rend[index]].next = &manager.rows[Rend[index+1]];
        manager.rows[986011+index].next = &manager.rows[986012+index];
    }
    for (unsigned index = 0; index < Rend.size(); ++index)
        for (bool storedReplacement : {false, true})
        {
            Player player;
            player.level = levels[index];
            player.learnSpell(Rend[index], false, false);
            player.addActionButton(2, storedReplacement ? 986011 + index : Rend[index], ACTION_BUTTON_SPELL);
            player.addActionButton(99, 986011 + index, ACTION_BUTTON_SPELL);
            player.actions.emplace(17, ActionButton{12345, 64});
            player.clientActions = {{2,986011+index},{99,986011+index},{17,12345}};
            for (unsigned cycle = 0; cycle < 12; ++cycle)
                for (unsigned form : {0u, 1u, 3u, FORM_BEAR, FORM_DIREBEAR})
                {
                    player.form = form;
                    Synchronize(&player);
                    bool const bear = form == FORM_BEAR || form == FORM_DIREBEAR;
                    unsigned const displayed = bear ? 986011 + index : Rend[index];
                    assert(player.clientActions.at(2) == displayed);
                    assert(player.clientActions.at(99) == displayed);
                    assert(player.actions.at(2).action == Rend[index]);
                    assert(player.actions.at(99).action == Rend[index]);
                    assert(player.HasSpell(986011+index) == bear);
                    assert(player.clientActions.at(17) == 12345 && player.actions.at(17).action == 12345);
                }
            player.authorized = false;
            Synchronize(&player);
            assert(player.clientActions.at(2) == Rend[index] && !player.HasSpell(986011+index));
            player.authorized = true;
            Synchronize(&player);
            assert(player.clientActions.at(2) == 986011+index);
        }
    for (bool storedReplacement : {false, true})
    {
        Player player;
        player.learnSpell(772, false, false);
        assert(player.HasActiveSpell(986011));
        player.addActionButton(2, storedReplacement ? 986011 : 772, ACTION_BUTTON_SPELL);
        player.addActionButton(99, 986011, ACTION_BUTTON_SPELL);
        player.actions.emplace(17, ActionButton{12345, 64});
        player.clientActions = {{2,986011},{99,986011},{17,12345}};
        for (unsigned index = 1; index < Rend.size(); ++index)
        {
            player.level = levels[index];
            auto before = player.packets.size();
            player.learnSpell(Rend[index], false, false);
            assert(player.HasActiveSpell(Rend[index]) && player.HasActiveSpell(986011+index));
            assert(!player.HasSpell(986010+index));
            assert(player.clientActions.at(2) == 986011+index);
            assert(player.clientActions.at(99) == 986011+index);
            assert(player.actions.at(2).action == Rend[index] && player.actions.at(99).action == Rend[index]);
            assert(player.actions.at(17).action == 12345 && player.clientActions.at(17) == 12345);
            assert(player.packets.at(before).opcode == SMSG_SUPERCEDED_SPELL);
            assert(player.packets.at(before).values == (std::vector<unsigned>{986010+index,Rend[index]}));
            Synchronize(&player);
            assert(player.clientActions.at(2) == 986011+index);
        }
    }
    for (bool area : {false,true})
    {
        Player player;
        player.area = area;
        player.authorized = false;
        player.m_spells[772] = std::make_shared<PlayerSpell>();
        player.actions.emplace(2, ActionButton{772,ACTION_BUTTON_SPELL});
        player.clientActions.emplace(2,772);
        player.learnSpell(6546,false,false);
        assert(player.clientActions.at(2) == 6546);
        assert(!player.HasSpell(986011) && !player.HasSpell(986012));
        assert(player.packets.front().values == (std::vector<unsigned>{772,6546}));
    }
    Player stale;
    stale.authorized = false;
    stale.m_spells[772] = std::make_shared<PlayerSpell>();
    stale.m_spells[986011] = std::make_shared<PlayerSpell>();
    stale.m_spells[986011]->Active = false;
    stale.m_temporarySpellReplacements[772] = 986011;
    stale.clientActions[2] = 772;
    stale.learnSpell(6546,false,false);
    assert(stale.packets.front().values == (std::vector<unsigned>{772,6546}));
    std::puts("PASS actual addSpell/temporary replacement/grant/synchronization/packet producers: all nine Carnage rank upgrades, both saved button forms, two slots, unrelated macro, stale mapping and realm/enchant-off isolation");
}
