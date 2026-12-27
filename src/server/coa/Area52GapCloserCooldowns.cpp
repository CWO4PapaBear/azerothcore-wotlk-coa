#include "Area52GapCloserCooldowns.h"
#include "AscensionFreePick.h"
#include "GameTime.h"
#include "Player.h"
#include "Spell.h"
#include "SpellInfo.h"
#include "SpellMgr.h"
#include "WorldPacket.h"
#include <algorithm>
#include <set>

namespace
{
constexpr uint16 GapCategory = 1158;
constexpr uint32 SharedRecovery = 8000;

std::set<uint32> GapRoots(Player const* player, uint32 spellId)
{
    std::set<uint32> roots;
    auto const append = [&](uint32 id)
    {
        SpellInfo const* info = sSpellMgr->GetSpellInfo(id);
        if (info && info->GetCategory() == GapCategory)
        {
            uint32 const root = sSpellMgr->GetFirstSpellInChain(id);
            roots.insert(root ? root : id);
        }
    };
    append(spellId);
    for (uint32 origin : player->GetSpellInteractionOrigins(spellId))
        append(origin);
    return roots;
}
}

bool Area52GapCloserCooldowns::Apply(Player* player, SpellInfo const* info, std::uint32_t itemId,
    Spell const* spell, bool infinite)
{
    if (!AscensionFreePick::Applies(player) || !info || !spell || itemId || infinite || spell->IsTriggered() ||
        player->GetCommandStatus(CHEAT_COOLDOWN) || !player->HasActiveSpell(info->Id))
        return false;
    auto const sourceRoots = GapRoots(player, info->Id);
    if (sourceRoots.empty())
        return false;

    uint32 const now = GameTime::GetGameTimeMS().count();
    PacketCooldowns changed;
    for (auto const& entry : player->GetSpellMap())
    {
        uint32 const id = entry.first;
        if (!player->HasActiveSpell(id))
            continue;
        auto const targetRoots = GapRoots(player, id);
        if (targetRoots.empty() || std::any_of(targetRoots.begin(), targetRoots.end(),
            [&](uint32 root) { return sourceRoots.contains(root); }))
            continue;
        auto const& cooldowns = player->GetSpellCooldownMap();
        auto const existing = cooldowns.find(id);
        if (existing != cooldowns.end() && existing->second.end > now &&
            existing->second.end - now >= SharedRecovery)
            continue;
        player->_AddSpellCooldown(id, GapCategory, 0, SharedRecovery, true, true);
        changed.emplace(id, SharedRecovery);
    }
    if (!changed.empty())
    {
        WorldPacket packet;
        player->BuildCooldownPacket(packet, SPELL_COOLDOWN_FLAG_NONE, changed);
        player->SendDirectMessage(&packet);
    }
    return true;
}
