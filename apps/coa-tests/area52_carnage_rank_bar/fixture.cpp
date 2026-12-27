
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
bool BuffSourcesReady(Player* player) { return player->loaded; }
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

    for (auto bear : {5487u,9634u})
    {
        Player player;
        player.form = 0;
        player.learnSpell(772,false,false);
        assert(!player.HasSpell(986011));
        player.m_spells[bear] = std::make_shared<PlayerSpell>();
        Synchronize(&player);
        for (unsigned i=0;i<10;++i)
        {
            player.level=levels[i];
            if (i) player.learnSpell(Rend[i],false,false);
            assert(player.HasActiveSpell(Rend[i]));
            assert(player.HasActiveSpell(986011+i));
            if (i) assert(!player.HasActiveSpell(986010+i));
            player.addActionButton(2,Rend[i],ACTION_BUTTON_SPELL);
            player.addActionButton(99,986011+i,ACTION_BUTTON_SPELL);
            player.clientActions={{2,Rend[i]},{99,986011+i},{17,12345}};
            auto count=player.packets.size();
            for (int login=0;login<2;++login) {
                player.loaded=false;
                Synchronize(&player);
                assert(player.HasActiveSpell(986011+i));
                player.loaded=true;
                Synchronize(&player);
                assert(player.packets.size()==count);
            }
            for(unsigned repeat=0;repeat<12;++repeat)
                for(auto form:{0u,1u,3u,FORM_BEAR,FORM_DIREBEAR})
                {
                    player.form=form;
                    Synchronize(&player);
                    assert(player.HasActiveSpell(Rend[i]) && player.HasActiveSpell(986011+i));
                    assert(!player.GetRegisteredTemporarySpellReplacement(Rend[i]));
                    assert(player.clientActions.at(2)==Rend[i] && player.clientActions.at(99)==986011+i);
                    assert(player.clientActions.at(17)==12345 && player.packets.size()==count);
                }
        }
        player.authorized=false;
        Synchronize(&player);
        assert(!player.HasSpell(986020) && player.HasActiveSpell(47465));
        player.authorized=true;
        Synchronize(&player);
        assert(player.HasActiveSpell(986020));
        player.m_spells.erase(bear);
        Synchronize(&player);
        assert(!player.HasSpell(986020));
    }
    for(bool realm:{false,true})
    {
        Player player;
        player.area=realm;
        player.m_spells[5487]=std::make_shared<PlayerSpell>();
        player.learnSpell(772,false,false);
        assert(player.HasSpell(986011)==realm);
        player.m_spells.erase(772);
        Synchronize(&player);
        assert(!player.HasSpell(986011));
    }
    std::puts("PASS permanent grant while eligible, independent action slots, 1200 shifts, all rank transitions, loss and regain, realm isolation");
}
