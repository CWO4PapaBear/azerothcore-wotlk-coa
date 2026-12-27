#include "Area52StewardSpellLevels.h"
#include "Area52Worldforged.h"
#include "Area52LoneWolf.h"
#include "Area52VeiledShadows.h"
/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
<<<<<<<< HEAD:src/server/coa/AscensionRealmFreepick.cpp

#include "AscensionRealmFreepick.h"
#include "Area52MysticRealm.h"
#include "AscensionFreepickRules.h"
#include "AscensionCoATalentState.h"
#include "AscensionWildcard.h"
#include "AscensionSpecialization.h"
#include "Battleground.h"
#include "Chat.h"
#include "ChatCommand.h"
#include "CommandScript.h"
========
#include "AscensionFreePick.h"
#include "AscensionClassMechanics.h"
#include "ClientDBC.h"
>>>>>>>> refs/prreview/144:src/server/coa/AscensionFreepick.cpp
#include "Config.h"
#include "AscensionPrestigeReset.h"
#include "AscensionSpecialization.h"
#include "AscensionMysticEnchant.h"
#include "AscensionRemovedSpellActionBars.h"
#include "AscensionFreePickLinkedSpells.h"
#include "Area52CompanionTraining.h"
#include "Area52BuildSelection.h"
#include "Area52ActiveBuild.h"
#include "AscensionMysticEnchantCatalog.h"
#include "AscensionMysticSpellGrants.h"
#include "AscensionCoAConfig.h"
#include "AscensionRacialAbilities.h"
#include "DBCStores.h"
#include "ObjectMgr.h"
#include "QuestDef.h"
#include "Log.h"
#include "Player.h"
#include "Item.h"
#include "ScriptMgr.h"
#include "SpellInfo.h"
#include "Spell.h"
#include "Random.h"
#include "SpellScript.h"
#include "Chat.h"
#include "Pet.h"
#include "WorldPacket.h"
#include "SpellAuras.h"
#include "SpellAuraEffects.h"
#include "SpellMgr.h"
#include "WorldSession.h"
#include <algorithm>
#include <chrono>
#include <limits>
#include <set>
#include <utility>

void RefreshArea52DruidControlContracts();
void RefreshArea52StewardTalentContracts();

namespace AscensionFreePick
{
namespace
{
Catalog Data;
bool Active = false;
std::set<std::uint32_t> ClassSpells;
std::set<uint32> TalentSpells;
constexpr char SelectionSetting[] = "core.ascension_freepick_entries";

bool RacialSpell(Player const* player, uint32 spell)
{
<<<<<<<< HEAD:src/server/coa/AscensionRealmFreepick.cpp
    return std::string(BUILD_SETTING) + ".build." + std::to_string(index);
}

std::string SpecializationBarSetting(std::uint32_t index)
{
    return std::string(BUILD_SETTING) + ".bar." + std::to_string(index);
}

std::vector<Entry> StoredEntries(Player const* player, std::string const& setting = BUILD_SETTING)
{
    std::vector<Entry> entries;
    PlayerSettingVector const* stored = player->FindPlayerSettings(setting);
    if (!stored || stored->empty())
        return entries;
    std::size_t const count = std::min<std::size_t>((*stored)[0].value, stored->size() - 1);
    for (std::size_t index = 1; index <= count; ++index)
    {
        uint32 const value = (*stored)[index].value;
        Entry const entry{ value / RANK_FACTOR, value % RANK_FACTOR };
        if (entry.Rank && Loaded.Find(entry.EntryId))
            entries.push_back(entry);
    }
    return entries;
}

void Store(Player* player, std::vector<Entry> const& entries, std::string const& setting = BUILD_SETTING)
{
    std::size_t previous = 0;
    if (PlayerSettingVector const* stored = player->FindPlayerSettings(setting))
        previous = stored->size();
    player->UpdatePlayerSetting(setting, 0, uint32(entries.size()));
    for (std::size_t index = 0; index < entries.size(); ++index)
        player->UpdatePlayerSetting(setting, uint32(index + 1),
            entries[index].EntryId * RANK_FACTOR + entries[index].Rank);
    for (std::size_t index = entries.size() + 1; index < previous; ++index)
        player->UpdatePlayerSetting(setting, uint32(index), 0);
}

void StoreActionBars(Player* player, std::uint32_t specialization)
{
    std::string const setting = SpecializationBarSetting(specialization);
    for (uint8 button = 0; button < MAX_ACTION_BUTTONS; ++button)
    {
        ActionButton const* action = player->GetActionButton(button);
        uint32 packed = action ? action->packedData : 0;
        if (action && action->GetType() == ACTION_BUTTON_SPELL)
            packed = player->GetSavedActionButtonSpell(action->GetAction()) |
                (uint32(ACTION_BUTTON_SPELL) << 24);
        else if (!action && player->IsActionButtonFinalizationDeferred())
            packed = player->GetDeferredActionButtonPacked(button);
        player->UpdatePlayerSetting(setting, button, packed);
    }
}

void RestoreActionBars(Player* player, std::uint32_t specialization)
{
    PlayerSettingVector const* stored = player->FindPlayerSettings(SpecializationBarSetting(specialization));
    for (uint8 button = 0; button < MAX_ACTION_BUTTONS; ++button)
    {
        uint32 const packed = stored && button < stored->size() ? (*stored)[button].value : 0;
        if (packed)
        {
            uint32 action = ACTION_BUTTON_ACTION(packed);
            uint8 const type = uint8(ACTION_BUTTON_TYPE(packed));
            if (type == ACTION_BUTTON_SPELL)
            {
                sScriptMgr->OnPlayerNormalizeActionButtonSpell(player, action, true);
                action = player->ResolveActiveActionButtonSpell(action);
            }
            player->addActionButton(button, action, type);
        }
    }
    player->SendActionButtons(1);
}

void SendKnownEntries(Player* player)
{
    std::vector<uint8> const body = AscensionCoATalentState::KnownEntriesPayload(KnownEntries(player));
    WorldPacket known(SMSG_CHARACTER_ADVANCEMENT_KNOWN_ENTRIES, body.size());
    known.append(body.data(), body.size());
    player->SendDirectMessage(&known);
}

void SendSpecializationState(Player* player)
{
    WorldPacket active(SMSG_CHARACTER_ADVANCEMENT_ACTIVE_SPEC, sizeof(uint32) * 2);
    active << ActiveSpecialization(player) << uint32(AscensionWildcard::SPECIALIZATION_COUNT);
    player->SendDirectMessage(&active);
    SendKnownEntries(player);
}

UnitCheck UnitRules(Player const* player)
{
    return [player](std::uint32_t slot, Row const& row)
    {
        switch (slot)
        {
            case LEARN_NOT_IN_BATTLEGROUNDS:
            {
                if (row.Type == ENTRY_TALENT || !player->GetMap()->IsBattlegroundOrArena())
========
    for (auto const& skill : AscensionRacialAbilities::Skills)
        if (skill.RaceId == player->getRace())
            for (auto const* ability : GetSkillLineAbilitiesBySkillLine(skill.SkillId))
                if (ability->Spell == spell &&
                    AscensionRacialAbilities::CanLearn(*ability, player->getRace(), player->getClass()))
>>>>>>>> refs/prreview/144:src/server/coa/AscensionFreepick.cpp
                    return true;
                    return false;
}

void ExpandGrantedSpells(std::set<uint32>& spells, bool ranks, bool triggers = false)
{
    std::vector<uint32> pending(spells.begin(), spells.end());
    for (std::size_t i = 0; i < pending.size(); ++i)
    {
        auto add = [&](uint32 spell)
        {
            if (spell && spells.insert(spell).second)
                pending.push_back(spell);
        };
        uint32 const spell = pending[i];
        if (ranks)
        {
            add(sSpellMgr->GetFirstSpellInChain(spell));
            add(sSpellMgr->GetNextSpellInChain(spell));
            }
        if (auto const* info = sSpellMgr->GetSpellInfo(spell))
            for (auto const& effect : info->GetEffects())
                if (effect.IsEffect(SPELL_EFFECT_LEARN_SPELL) ||
                    (triggers && effect.IsEffect(SPELL_EFFECT_TRIGGER_SPELL)))
                    add(effect.TriggerSpell);
        for (auto const& group : LinkedSpellGroups)
            if (group.Parent == spell)
                for (auto child : group.Children)
                    add(child);
    }
}

void ExpandBuffSources(std::set<uint32>& spells)
{
    ExpandGrantedSpells(spells, true);
    std::vector<uint32> pending(spells.begin(), spells.end());
    for (std::size_t i = 0; i < pending.size(); ++i)
    {
        auto add = [&](uint32 spell)
        {
            if (spell && spells.insert(spell).second)
                pending.push_back(spell);
        };
        if (auto const* info = sSpellMgr->GetSpellInfo(pending[i]))
            for (auto const& effect : info->GetEffects())
                add(effect.TriggerSpell);
        for (auto type : {SPELL_LINK_CAST, SPELL_LINK_HIT, SPELL_LINK_AURA})
            if (auto const* linked = sSpellMgr->GetSpellLinked(int32(pending[i]) + type))
                for (auto spell : *linked)
                    if (spell > 0)
                        add(uint32(spell));
    }
}

void RemoveSelectionBuffs(Player* player, std::set<uint32> removed, std::set<uint32> retained)
{
    for (auto const& grant : AscensionMysticEnchant::SpellGrants)
        if (AscensionMysticEnchant::GrantsActive(player, grant.Enchant))
            retained.insert(grant.Spell);
    ExpandBuffSources(removed);
    ExpandBuffSources(retained);
    std::set<uint32> cleanup;
    bool changed;
    do
    {
        changed = false;
        for (auto const& [id, application] : player->GetAppliedAuras())
        {
            auto const* aura = application->GetBase();
            if (aura->GetCasterGUID() != player->GetGUID() || retained.contains(id))
                continue;
            auto const* source = aura->GetTriggeredByAuraSpellInfo();
            if (removed.contains(id) || (source && removed.contains(source->Id)
                && !retained.contains(source->Id)))
            {
                cleanup.insert(id);
                changed = removed.insert(id).second || changed;
            }
        }
    } while (changed);
    for (auto spell : cleanup)
        player->RemoveAurasDueToSpell(spell, player->GetGUID());
}

std::set<std::uint32_t> SelectedSpells(std::vector<KnownEntry> const& entries)
{
    std::set<std::uint32_t> spells;
    for (auto const& pick : entries)
        if (auto const found = Data.Entries.find(pick.EntryId); found != Data.Entries.end())
            for (std::size_t rank = 0; rank < std::min<std::size_t>(pick.Rank, found->second.Spells.size()); ++rank)
                spells.insert(found->second.Spells[rank]);
    for (auto const& group : LinkedSpellGroups)
        if (spells.contains(group.Parent))
            for (auto child : group.Children)
                if (child)
                    spells.insert(child);
    ExpandGrantedSpells(spells, false);
    return spells;
}
}

void Initialize(bool enabled)
{
    Active = enabled && LoadCatalog(Data);
    sSpellMgr->RefreshArea52DanceOfDeathProc();
    RefreshArea52DruidControlContracts();
    RefreshArea52StewardTalentContracts();
    ClassSpells.clear();
    TalentSpells.clear();
    if (Active)
    {
        for (auto const& [id, entry] : Data.Entries)
            for (auto spell : entry.Spells)
            {
                ClassSpells.insert(spell);
                if (entry.TE)
                    TalentSpells.insert(spell);
                std::set<std::uint32_t> visited;
                for (auto rank = sSpellMgr->GetFirstSpellInChain(spell); rank && visited.insert(rank).second;
                    rank = sSpellMgr->GetNextSpellInChain(rank))
                    ClassSpells.insert(rank);
            }
        for (uint32 i = 0; i < sSkillLineAbilityStore.GetNumRows(); ++i)
            if (auto const* ability = sSkillLineAbilityStore.LookupEntry(i); ability && ability->ClassMask)
                if (auto const* skill = sSkillLineStore.LookupEntry(ability->SkillLine);
                    skill && skill->categoryId == SKILL_CATEGORY_CLASS)
                    ClassSpells.insert(ability->Spell);
        ExpandGrantedSpells(ClassSpells, true);
    }
    std::set<uint32> chargeSpells;
    if (Active)
    {
        for (auto const& [id, entry] : Data.Entries)
            chargeSpells.insert(entry.Spells.begin(), entry.Spells.end());
        AscensionMysticEnchant::Catalog enchants;
        if (sConfigMgr->GetOption<bool>("CoA.FreePickMysticEnchants.Enable", false) &&
            AscensionMysticEnchant::LoadCatalog(enchants, GetClientDBCPath("MysticEnchant.dbc")))
        {
            for (auto const& [spell, entry] : enchants.BySpell)
                chargeSpells.insert(spell);
            for (auto const& grant : AscensionMysticEnchant::SpellGrants)
                if (enchants.BySpell.contains(grant.Enchant))
                    chargeSpells.insert(grant.Spell);
        }
        std::vector<uint32> pending(chargeSpells.begin(), chargeSpells.end());
        for (std::size_t i = 0; i < pending.size(); ++i)
        {
            auto add = [&](uint32 spell)
            {
                if (spell && chargeSpells.insert(spell).second)
                    pending.push_back(spell);
            };
            uint32 const spell = pending[i];
            add(sSpellMgr->GetFirstSpellInChain(spell));
            add(sSpellMgr->GetNextSpellInChain(spell));
            if (auto const* info = sSpellMgr->GetSpellInfo(spell))
                for (auto const& effect : info->GetEffects())
                    if (effect.IsEffect())
                        add(effect.TriggerSpell);
            for (auto const& group : LinkedSpellGroups)
                if (group.Parent == spell)
                    for (auto child : group.Children)
                        add(child);
        }
    }
    RefreshArea52SpellCharges(chargeSpells);
    Area52Worldforged::RefreshAccess();
    if (enabled)
        LOG_INFO("coa", "Free Pick advancement: enabled={}, entries={}, essence levels={}",
            Active, Data.Entries.size(), Data.Budgets.size());
}

bool Enabled()
{
    return Active;
}

bool Applies(Player const* player)
{
    if (!Active || !player || player->getClass() != CLASS_HERO)
        return false;
    auto const mask = sScriptMgr->OnPlayerGetGameModeMask(player);
    return !mask || !(*mask & ~QualityMode);
}

bool IsTalentRank(Player const* player, std::uint32_t spell)
{
    return Applies(player) && TalentSpells.contains(spell);
}

std::set<std::uint32_t> AuthorizedTalentSpells(Player const* player)
{
    auto spells = SelectedSpells(KnownEntries(player));
    for (auto const& grant : AscensionMysticEnchant::SpellGrants)
        if (AscensionMysticEnchant::GrantsActive(player, grant.Enchant))
            spells.insert(grant.Spell);
    ExpandGrantedSpells(spells, false);
    return spells;
}

float VeiledShadowsProcChance(Player const* player)
{
    if (!Applies(player) || !player->IsAlive() || !player->IsInWorld())
        return 0.0f;
    auto const approved = AuthorizedTalentSpells(player);
    for (uint32 rank : {15311u, 15274u})
        if (approved.contains(rank) && player->HasActiveSpell(rank))
            if (auto const* info = sSpellMgr->GetSpellInfo(rank))
                return info->ProcChance;
    return 0.0f;
}

float LoneWolfDamageMultiplier(Player const* player, SpellInfo const* spell)
{
    if (!Applies(player) || !spell || !player->IsAlive() || !player->IsInWorld()
        || (!player->HasActiveSpell(52783) && !player->HasActiveSpell(52785)))
        return 1.0f;
    auto const approved = AuthorizedTalentSpells(player);
    unsigned rank = approved.contains(52785) && player->HasActiveSpell(52785) ? 2
        : approved.contains(52783) && player->HasActiveSpell(52783) ? 1 : 0;
    if (!rank)
        return 1.0f;
    if (auto const* pet = player->GetPet(); pet && pet->IsAlive() && pet->IsInWorld())
        return 1.0f;
    for (auto const* controlled : player->m_Controlled)
        if (controlled && (controlled->IsPet() || controlled->IsGuardian())
            && controlled->GetOwnerGUID() == player->GetGUID()
            && controlled->IsAlive() && controlled->IsInWorld())
            return 1.0f;
    bool hunter = spell->SpellFamilyName == SPELLFAMILY_HUNTER;
    if (!hunter)
        for (uint32 original : player->GetSpellInteractionOrigins(spell->Id))
            if (auto const* origin = sSpellMgr->GetSpellInfo(original);
                origin && origin->SpellFamilyName == SPELLFAMILY_HUNTER)
            {
                hunter = true;
                break;
            }
    return hunter ? 1.0f + 0.04f * rank : 1.0f;
}

static bool SynchronizeCarefulAim(Player* player)
{
    constexpr std::array<uint32, 3> ranks = {34482, 34483, 34484};
    constexpr std::array<uint32, 3> helpers = {834482, 834483, 834484};
    uint32 wanted = 0;
    if (player->HasActiveSpell(84865)) // Area 52 Primary Stat: Agility
        for (std::size_t i = 0; i < ranks.size(); ++i)
            if (player->HasActiveSpell(ranks[i]))
                wanted = helpers[i];

    bool changed = false;
    for (uint32 helper : helpers)
        if (helper != wanted && player->HasAura(helper, player->GetGUID()))
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    if (wanted && !player->HasAura(wanted, player->GetGUID()))
    {
        player->CastSpell(player, wanted, true);
        changed |= player->HasAura(wanted, player->GetGUID());
    }
    return changed;
}

static bool SynchronizeThreatCapstones(Player* player)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    bool const wanted = player->HasActiveSpell(12712) || player->HasActiveSpell(30674);
    bool const present = player->HasAura(957339, player->GetGUID());
    if (wanted && !present)
    {
        player->CastSpell(player, 957339, true);
        return player->HasAura(957339, player->GetGUID());
    }
    if (!wanted && present && !player->HasActiveSpell(957339))
    {
        player->RemoveAurasDueToSpell(957339, player->GetGUID());
                return true;
        }
    return false;
}

static bool SynchronizeStewardTalentHelpers(Player* player)
{
    bool changed = false;
    for (auto const& [parent, helper] : {std::pair<uint32, uint32>{857866, 857867},
        {31579, 731579}, {31582, 731582}, {31583, 731583},
        {30288, 830288}, {30289, 830289}, {30290, 830290},
        {16513, 816513}, {16514, 816514}, {16515, 816515}})
    {
        bool const wanted = player->HasAura(parent, player->GetGUID());
        bool const present = player->HasAura(helper, player->GetGUID());
        if (wanted && !present)
        {
            player->CastSpell(player, helper, true);
            changed |= player->HasAura(helper, player->GetGUID());
        }
        else if (!wanted && present && !player->HasSpell(helper))
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    }
    return changed;
}

bool SynchronizeImprovedTrueshot(Player* player, uint32 changingSpell, bool apply, bool ownCaster)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    bool const trueshot = changingSpell == 19506 && ownCaster ? apply :
        player->HasAura(19506, player->GetGUID());
    uint32 desired = 0;
    for (auto const& [rank, helper] : {std::pair<uint32, uint32>{435105, 435103}, {435104, 435102}})
    {
        bool const active = changingSpell == rank && ownCaster ? apply :
            player->HasAura(rank, player->GetGUID());
        if (trueshot && active)
        {
            desired = helper;
            break;
        }
    }
    bool changed = false;
    for (uint32 helper : {435102u, 435103u})
    {
        if (player->HasSpell(helper))
            continue;
        bool const present = player->HasAura(helper, player->GetGUID());
        if (helper == desired && !present)
        {
            player->CastSpell(player, helper, true);
            changed |= player->HasAura(helper, player->GetGUID());
        }
        else if (helper != desired && present)
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    }
    return changed;
}

static bool SynchronizeHeartOfWild(Player* player, uint32 removedAura)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    auto activeForm = [&](uint32 original)
    {
        for (auto const& [spell, application] : player->GetAppliedAuras())
            if (spell != removedAura && !application->GetRemoveMode() &&
                application->GetBase()->GetCasterGUID() == player->GetGUID() &&
                player->MatchesSpellInteraction(spell, original))
                return true;
        return false;
    };
    uint32 desired = 0;
    if ((player->GetShapeshiftForm() == FORM_BEAR || player->GetShapeshiftForm() == FORM_DIREBEAR) &&
        (activeForm(5487) || activeForm(9634)))
        desired = 24899;
    else if (player->GetShapeshiftForm() == FORM_CAT && activeForm(768))
        desired = 24900;
    AuraEffect const* talent = nullptr;
    for (uint32 rank : {17003u, 17004u, 17005u})
        if (rank != removedAura && player->HasAura(rank, player->GetGUID()) &&
            CanLearnSpell(player, rank, false, true))
            talent = player->GetAuraEffect(rank, EFFECT_0);
    if (!talent)
        desired = 0;
    bool changed = false;
    for (uint32 helper : {24899u, 24900u})
    {
        if (player->HasSpell(helper))
            continue;
<<<<<<<< HEAD:src/server/coa/AscensionRealmFreepick.cpp
        player->removeActionButton(button);
        removed = true;
    }
    if (removed)
        player->SendActionButtons(1);
}

void ClearActionBars(Player* player)
{
    player->SendActionButtons(2);
    player->ClearDeferredActionButtons(true);
    for (uint8 button = 0; button < MAX_ACTION_BUTTONS; ++button)
        player->removeActionButton(button);
}

void SyncSpells(Player* player, std::vector<Entry> const& before, std::vector<Entry> const& after,
    bool keepActionBars = true)
{
    std::unordered_set<uint32> const granted = GrantedSpells(after);
    std::unordered_set<uint32> removed;
    for (Entry const& entry : before)
        if (Row const* row = Loaded.Find(entry.EntryId))
            for (std::uint32_t rank = row->MaxRank(); rank > 0; --rank)
                for (uint32 spellId : RankSpells(row->Spells[rank - 1]))
========
        Aura* aura = player->GetAura(helper, player->GetGUID());
        if (helper != desired)
>>>>>>>> refs/prreview/144:src/server/coa/AscensionFreepick.cpp
                {
            if (aura)
            {
                player->RemoveAurasDueToSpell(helper, player->GetGUID());
                changed = true;
            }
                        continue;
                }
        int32 const amount = std::max(0, talent->GetSpellInfo()->Effects[helper == 24900 ?
            EFFECT_1 : EFFECT_2].CalcValue(player));
        if (!aura)
    {
            player->CastCustomSpell(player, helper, &amount, nullptr, nullptr, true, nullptr, talent);
            changed = player->HasAura(helper, player->GetGUID()) || changed;
        }
        else if (AuraEffect* effect = aura->GetEffect(EFFECT_0); effect && effect->GetAmount() != amount)
        {
            effect->ChangeAmount(amount);
            changed = true;
        }
    }
    return changed;
}

bool SynchronizeCarnageTalentHelpers(Player* player, uint32 removedAura)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    auto authorized = [&](uint32 spell)
    {
        return spell != removedAura && player->HasAura(spell, player->GetGUID()) &&
            CanLearnSpell(player, spell, false, true);
    };
    auto activeBuff = [&](uint32 original)
    {
        for (auto const& [spell, application] : player->GetAppliedAuras())
            if (spell != removedAura && !application->GetRemoveMode() &&
                application->GetBase()->GetCasterGUID() == player->GetGUID() &&
                player->MatchesSpellInteraction(spell, original))
                return true;
        return false;
    };
    uint32 feralHelper = 0;
    for (auto const& [talent, helper] : {std::pair<uint32, uint32>{16947, 816947},
        {16948, 816948}, {16949, 816949}})
        if (authorized(talent))
            feralHelper = helper;
    bool const enrage = activeBuff(5229);
    bool const tiger = activeBuff(5217);
    if (!enrage && !tiger)
        feralHelper = 0;
    bool changed = SynchronizeHeartOfWild(player, removedAura);
    if (!player->HasSpell(62069))
        if (Aura* helper = player->GetAura(62069, player->GetGUID()))
            if (SpellInfo const* source = helper->GetTriggeredByAuraSpellInfo(); source &&
                (source->Id == 5487 || source->Id == 9634))
            {
                player->RemoveAurasDueToSpell(62069, player->GetGUID());
                changed = true;
            }
    for (uint32 helper : {816947u, 816948u, 816949u})
    {
        if (player->HasSpell(helper))
            continue;
        Aura* aura = player->GetAura(helper, player->GetGUID());
        if (helper != feralHelper)
        {
            if (aura)
            {
                player->RemoveAurasDueToSpell(helper, player->GetGUID());
                changed = true;
            }
            continue;
        }
        SpellInfo const* info = sSpellMgr->GetSpellInfo(helper);
        if (!info)
            continue;
        int32 const taken = enrage ? info->Effects[EFFECT_0].CalcValue(player) : 0;
        int32 const done = tiger ? info->Effects[EFFECT_1].CalcValue(player) : 0;
        if (!aura)
        {
            player->CastCustomSpell(player, helper, &taken, &done, nullptr, true);
            changed = player->HasAura(helper, player->GetGUID()) || changed;
        }
        else
            for (auto const& [index, value] : {std::pair<SpellEffIndex, int32>{EFFECT_0, taken}, {EFFECT_1, done}})
                if (AuraEffect* effect = aura->GetEffect(index); effect && effect->GetAmount() != value)
                {
                    effect->ChangeAmount(value);
                    changed = true;
                }
    }
    bool const elder = authorized(16931);
    if (!player->HasSpell(901115))
    {
        bool const present = player->HasAura(901115, player->GetGUID());
        if (elder && !present)
        {
            player->CastSpell(player, 901115, true);
            changed = player->HasAura(901115, player->GetGUID()) || changed;
        }
        else if (!elder && present)
        {
            player->RemoveAurasDueToSpell(901115, player->GetGUID());
            changed = true;
        }
        if (present != player->HasAura(901115, player->GetGUID()))
            for (auto const& [spell, application] : player->GetAppliedAuras())
                if (!application->GetRemoveMode() &&
                    application->GetBase()->GetCasterGUID() == player->GetGUID() &&
                    (spell == 760101 || spell == 2110101))
                    if (AuraEffect* effect = application->GetBase()->GetEffect(EFFECT_1))
                        effect->RecalculateAmount();
    }
    return changed;
}

bool SynchronizeTalentProcHelpers(Player* player)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    bool changed = false;
    bool const cobra = player->HasAura(53256, player->GetGUID()) ||
        player->HasAura(53259, player->GetGUID()) || player->HasAura(53260, player->GetGUID());
    if (!cobra && !player->HasSpell(53257) && player->HasAura(53257, player->GetGUID()))
    {
        player->RemoveAurasDueToSpell(53257, player->GetGUID());
        changed = true;
    }
    bool const frenzy = player->HasAura(19621, player->GetGUID()) ||
        player->HasAura(19622, player->GetGUID()) || player->HasAura(19623, player->GetGUID());
    Pet* pet = player->GetPet();
    if (!frenzy && pet && pet->getPetType() == HUNTER_PET &&
        pet->GetCreatureType() == CREATURE_TYPE_BEAST && pet->GetOwner() == player && !pet->HasSpell(19615))
        if (Aura* helper = pet->GetAura(19615, pet->GetGUID()))
            if (SpellInfo const* source = helper->GetTriggeredByAuraSpellInfo(); source && source->Id == 20784)
            {
                pet->RemoveAurasDueToSpell(19615, pet->GetGUID());
                changed = true;
            }
    if (!player->HasSpell(62606))
        if (Aura* helper = player->GetAura(62606, player->GetGUID()))
            if (SpellInfo const* source = helper->GetTriggeredByAuraSpellInfo(); source &&
                (source->Id == 277401 || source->Id == 277402) &&
                !CanLearnSpell(player, source->Id, false, true))
            {
                player->RemoveAurasDueToSpell(62606, player->GetGUID());
                changed = true;
            }
    if (!player->HasSpell(60503))
        if (Aura* helper = player->GetAura(60503, player->GetGUID()))
            if (SpellInfo const* source = helper->GetTriggeredByAuraSpellInfo(); source &&
                (source->Id == 56636 || source->Id == 56637 || source->Id == 56638) &&
                !CanLearnSpell(player, source->Id, false, true))
            {
                player->RemoveAurasDueToSpell(60503, player->GetGUID());
                changed = true;
    }

    bool const elementalFocus = player->HasAura(16164, player->GetGUID()) ||
        player->HasAura(816164, player->GetGUID());
    if (!elementalFocus && !player->HasActiveSpell(16246) && player->HasAura(16246, player->GetGUID()))
    {
        player->RemoveAurasDueToSpell(16246, player->GetGUID());
        changed = true;
    }

    bool const lightningMastery = player->HasAura(16578, player->GetGUID()) ||
        player->HasAura(16579, player->GetGUID()) || player->HasAura(16580, player->GetGUID()) ||
        player->HasActiveSpell(453313);
    if (!lightningMastery)
        for (uint32 helper : {453313u, 453314u})
            if (!player->HasActiveSpell(helper) && player->HasAura(helper, player->GetGUID()))
            {
                player->RemoveAurasDueToSpell(helper, player->GetGUID());
                changed = true;
            }

    changed |= SynchronizeCarnageTalentHelpers(player, 0);

    return changed;
}

bool SynchronizeSharedTalentBuffs(Player* player)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    if (!AscensionMysticEnchant::BuffSourcesReady(player))
        return false;
    std::set<uint32> const helpers{12536, 16886, 410401, 14143, 14149, 17941, 34936, 71162, 71165, 410605};
    if (std::none_of(helpers.begin(), helpers.end(), [&](uint32 id) { return player->HasAura(id, player->GetGUID()); }))
        return false;
    std::set<uint32> roots;
    for (auto const& [spell, record] : player->GetSpellMap())
        if (player->HasActiveSpell(spell) && AscensionMysticEnchant::CanRetainBuffSource(player, spell))
            roots.insert(spell);
    for (auto const& [spell, application] : player->GetAppliedAuras())
        if (!helpers.contains(spell) && application->GetBase()->GetCasterGUID() == player->GetGUID() &&
            AscensionMysticEnchant::CanRetainBuffSource(player, spell))
            roots.insert(spell);
    std::set<uint32> reachable;
    std::size_t work = 0;
    for (uint32 root : roots)
    {
        std::set<uint32> visited;
        std::vector<uint32> pending{root};
        for (std::size_t i = 0; i < pending.size(); ++i)
        {

            if (++work > 4096 || visited.size() >= 256 || pending.size() > 512)
                return false;
            uint32 spell = pending[i];
            if (!visited.insert(spell).second)
                continue;
            reachable.insert(spell);
            auto add = [&](uint32 child) { if (child && !visited.contains(child)) pending.push_back(child); };
            if (spell == 18094 || spell == 18095 || spell == 56218)
                add(17941);
            if (auto const* info = sSpellMgr->GetSpellInfo(spell))
                for (auto const& effect : info->GetEffects())

                    if (effect.Effect && effect.Effect != 164 && effect.TriggerSpell)
                        add(effect.TriggerSpell);
            for (auto type : {SPELL_LINK_CAST, SPELL_LINK_HIT, SPELL_LINK_AURA})
                if (auto const* linked = sSpellMgr->GetSpellLinked(int32(spell) + type))
                    for (auto child : *linked)
                        if (child > 0) add(uint32(child));
            for (auto const& group : LinkedSpellGroups)
                if (group.Parent == spell)
                    for (auto child : group.Children) add(child);
        }
    }
    bool changed = false;
    for (uint32 helper : helpers)
        if (!reachable.contains(helper) && player->HasAura(helper, player->GetGUID()))
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    return changed;
}

bool SynchronizeTalentRanks(Player* player)
{
    if (!Applies(player) || !player->IsInWorld())
        return false;
    auto const approved = AuthorizedTalentSpells(player);
    bool changed = false;
    for (auto spell : TalentSpells)
        if (!approved.contains(spell) && (player->HasSpell(spell) || player->HasAura(spell)))
        {
            player->removeSpell(spell, SPEC_MASK_ALL, false);
            player->RemoveAurasDueToSpell(spell, player->GetGUID());
            changed = true;
        }
    for (auto spell : TalentSpells)
        if (approved.contains(spell) && !player->HasSpell(spell))
        {
            player->learnSpell(spell);
            changed |= player->HasSpell(spell);
        }
    for (auto spell : TalentSpells)
        if (approved.contains(spell) && player->HasSpell(spell))
            if (auto const* info = sSpellMgr->GetSpellInfo(spell); info && info->IsPassive() && info->HasAnyAura())
            {
                bool higher = false;
                std::set<uint32> visited;
                for (auto next = sSpellMgr->GetNextSpellInChain(spell); next && visited.insert(next).second;
                    next = sSpellMgr->GetNextSpellInChain(next))
                    higher |= approved.contains(next) && player->HasSpell(next);
                if (higher)
                {
                    if (player->HasAura(spell, player->GetGUID()))
                    {
                        player->RemoveAurasDueToSpell(spell, player->GetGUID());
                        changed = true;
                    }
                }
                else if (player->IsNeedCastPassiveSpellAtLearn(info) && !player->HasAura(spell))
                {
                    player->CastSpell(player, spell, true);
                    changed |= player->HasAura(spell);
                }
            }
    for (uint32 helper : {998785u, 998786u})
        if (player->HasAura(helper, player->GetGUID()))
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    for (auto const& [parent, helper] : {std::pair<uint32, uint32>{16256, 16257},
        {47258, 54274}, {47259, 54276}, {47260, 54277},
        {44400, 966120}, {44402, 966121}, {44403, 966122}, {44403, 844405},
        {31571, 57529}, {31572, 57531},
        {52795, 59887}, {52797, 59888}, {52798, 59889}, {52799, 59890}, {52800, 59891},
        {16899, 16900}, {20711, 27727}, {16281, 16277}, {16282, 16278}, {30816, 965970}, {30818, 966150}, {30819, 966151},
        {30664, 412000}, {30665, 412001}, {30666, 412002}, {51479, 411252},
        {209452, 200067}, {53379, 853379}, {53484, 853484}, {53648, 853648}, {25958, 825958},
        {53379, 965715}, {53484, 965716}, {53648, 965717}})
        if (!player->HasAura(parent) && !player->HasSpell(helper) && player->HasAura(helper, player->GetGUID()))
        {
            player->RemoveAurasDueToSpell(helper, player->GetGUID());
            changed = true;
        }
    changed |= SynchronizeSharedTalentBuffs(player);
    changed |= SynchronizeStewardTalentHelpers(player);
    changed |= SynchronizeThreatCapstones(player);
    changed |= SynchronizeCarefulAim(player);
    changed |= SynchronizeTalentProcHelpers(player);
    if (!player->HasAura(830816) || !(player->HasAura(84864) || player->HasAura(84865)))
        for (uint32 buff : {830822u, 840822u})
            if (player->HasAura(buff, player->GetGUID()))
            {
                player->RemoveAurasDueToSpell(buff, player->GetGUID());
                changed = true;
            }
    return changed;
}

std::uint32_t LinkedSpellRequiredLevel(std::uint32_t spell)
{
    for (auto const& group : LinkedSpellGroups)
        if (group.Parent == 2842 && std::find(group.Children.begin(), group.Children.end(), spell) != group.Children.end())
        {
            auto const* info = sSpellMgr->GetSpellInfo(spell);
            return info ? std::max(info->BaseLevel, info->SpellLevel) : uint32(-1);
        }
    return 0;
}

bool CanLearnSpell(Player const* player, std::uint32_t spell, bool temporary, bool alreadyOwned)
{
    if (Applies(player) && !alreadyOwned && player->GetLevel() < LinkedSpellRequiredLevel(spell))
        return false;
    if (IsTalentRank(player, spell))
        return AuthorizedTalentSpells(player).contains(spell);
    if (Applies(player) && (spell == 6991 || spell == 1106991 || spell == 1356991))
        return false;
    bool const companion = std::any_of(LinkedSpellGroups.begin(), LinkedSpellGroups.end(),
        [spell](auto const& group)
        {
            return ClassSpells.contains(group.Parent) &&
                std::find(group.Children.begin(), group.Children.end(), spell) != group.Children.end();
        });
    return !Applies(player) || alreadyOwned || RacialSpell(player, spell) ||
        std::find(SpecializationSpells.begin(), SpecializationSpells.end(), spell) != SpecializationSpells.end() ||
        (!ClassSpells.contains(spell) && !companion) ||
        SpellLearningScope::Allows(player, spell) ||
        (temporary && SelectedSpells(KnownEntries(player)).contains(spell));
}

bool RemoveQuestGrantedClassSpells(Player* player)
{
    if (!Applies(player))
        return false;
    std::set<uint32> approved = SelectedSpells(KnownEntries(player));
    for (auto const& grant : AscensionMysticEnchant::SpellGrants)
        if (AscensionMysticEnchant::GrantsActive(player, grant.Enchant))
            approved.insert(grant.Spell);
    ExpandGrantedSpells(approved, true);
    std::set<uint32> rewards;
    for (uint32 questId : player->getRewardedQuests())
        if (auto const* quest = sObjectMgr->GetQuestTemplate(questId))
        {
            uint32 const reward = quest->GetRewSpellCast() > 0 ? uint32(quest->GetRewSpellCast()) : quest->GetRewSpell();
            if (reward)
                rewards.insert(reward);
        }
    ExpandGrantedSpells(rewards, true, true);
    std::vector<uint32> remove;
    for (uint32 spell : rewards)
        if (ClassSpells.contains(spell) && !approved.contains(spell) && !RacialSpell(player, spell) && player->HasSpell(spell))
        {
            auto const* owners = player->FindPlayerSettings("core.freepick.mystic.grant." + std::to_string(spell));
            bool const enchanted = owners && std::any_of(owners->begin() + std::min<std::size_t>(1, owners->size()),
                owners->end(), [&](auto const& owner)
                {
                    return owner.value && AscensionMysticEnchant::GrantsActive(player, owner.value);
                });
            if (!enchanted)
                remove.push_back(spell);
        }
    for (uint32 spell : remove)
        player->removeSpell(spell, SPEC_MASK_ALL, false);
    return !remove.empty();
}

bool IsLinkedSpellParent(std::uint32_t spell)
{
    return spell == Area52CompanionTraining::Mastery || spell == Area52CompanionTraining::Runeforging || std::any_of(LinkedSpellGroups.begin(), LinkedSpellGroups.end(),
        [spell](auto const& group) { return group.Parent == spell; });
}

bool CanTrainCompanion(Player const* player, std::uint32_t spell)
{
    uint32 const parent = Area52CompanionTraining::Parent(spell);
    return Applies(player) && parent && player->HasSpell(parent);
}

bool LearnCompanion(Player* player, std::uint32_t spell)
{
    if (!CanTrainCompanion(player, spell) || player->HasSpell(spell) || !sSpellMgr->GetSpellInfo(spell))
        return false;
    std::set<std::uint32_t> const allowed = {spell};
    SpellLearningScope learning(player, allowed);
    player->learnSpell(spell);
    if (!player->HasSpell(spell))
        return false;
    player->UpdatePlayerSetting("core.freepick.companion." + std::to_string(spell), 0, 1);
    return true;
}

void OnAstralShiftControl(Unit* target, AuraEffect const* control)
{
    Player* player = target ? target->ToPlayer() : nullptr;
    if (!Applies(player) || !player->IsAlive() || !control ||
        !player->HasAura(51479, player->GetGUID()))
        return;
    if (control->GetAuraType() != SPELL_AURA_MOD_STUN && control->GetAuraType() != SPELL_AURA_MOD_FEAR &&
        control->GetAuraType() != SPELL_AURA_MOD_SILENCE)
        return;
    uint64 const mechanics = (1ULL << MECHANIC_STUN) | (1ULL << MECHANIC_FEAR) | (1ULL << MECHANIC_SILENCE);
    if (!(control->GetSpellInfo()->GetAllEffectsMechanicMask() & mechanics))
        return;
    for (CurrentSpellTypes slot : {CURRENT_GENERIC_SPELL, CURRENT_CHANNELED_SPELL})
    {
        Spell* current = player->GetCurrentSpell(slot);
        if (!current || current->IsTriggered() || current->GetSpellInfo()->IsPositive() ||
            !(current->GetSpellInfo()->GetSchoolMask() & SPELL_SCHOOL_MASK_NATURE))
            continue;
        if (slot == CURRENT_GENERIC_SPELL &&
            (current->getState() != SPELL_STATE_PREPARING || current->GetCastTime() <= 0))
            continue;
        if (slot == CURRENT_CHANNELED_SPELL && current->getState() != SPELL_STATE_CASTING)
            continue;
        player->CastSpell(player, 411252, true, nullptr, control);
        return;
    }
}

bool RestoreSelectedAbilitiesForLogin(Player* player)
{
    if (!Applies(player) || player->IsInWorld() || !player->GetSession() ||
        !player->GetSession()->PlayerLoading())
        return false;
    auto const selected = SelectedSpells(KnownEntries(player));
    SpellLearningScope learning(player, selected);
    bool changed = false;
    for (uint32 spell : selected)
        if (!TalentSpells.contains(spell) && !player->HasSpell(spell) && sSpellMgr->GetSpellInfo(spell) &&
            player->GetLevel() >= LinkedSpellRequiredLevel(spell))
        {
            player->learnSpell(spell);
            changed |= player->HasSpell(spell);
        }
    return changed;
}

bool SynchronizeLinkedSpells(Player* player)
{
    if (!Applies(player) || !player->IsInWorld() || !player->GetSession() || player->GetSession()->PlayerLogout())
        return false;
    std::set<std::uint32_t> wanted, managed;
    for (auto const& pick : KnownEntries(player))
        if (auto const found = Data.Entries.find(pick.EntryId); found != Data.Entries.end())
            for (std::size_t rank = 0; rank < std::min<std::size_t>(pick.Rank, found->second.Spells.size()); ++rank)
                wanted.insert(found->second.Spells[rank]);
    for (auto const& group : LinkedSpellGroups)
        if (ClassSpells.contains(group.Parent))
            for (auto child : group.Children)
                if (child && sSpellMgr->GetSpellInfo(child))
                {
                    managed.insert(child);
                    if (player->HasSpell(group.Parent) && player->GetLevel() >= LinkedSpellRequiredLevel(child))
                        wanted.insert(child);
                }
    std::vector<uint32> lessons(Area52CompanionTraining::Spells.begin(), Area52CompanionTraining::Spells.end());
    lessons.insert(lessons.end(), Area52CompanionTraining::Runes.begin(), Area52CompanionTraining::Runes.end());
    for (auto spell : lessons)
        if (player->GetPlayerSetting("core.freepick.companion." + std::to_string(spell), 0).value == 1)
        {
            managed.insert(spell);
            if (player->HasSpell(Area52CompanionTraining::Parent(spell)))
                wanted.insert(spell);
        }
    std::erase_if(wanted, [player](uint32 spell)
        { return player->GetLevel() < LinkedSpellRequiredLevel(spell); });
    for (auto rune : Area52CompanionTraining::Runes)
        if (sSpellMgr->GetSpellInfo(rune))
        {
            managed.insert(rune);
            if (player->HasSpell(Area52CompanionTraining::Runeforging))
                wanted.insert(rune);
        }
    bool changed = SynchronizeTalentRanks(player);
    bool const hadRuneforging = player->HasSkill(SKILL_RUNEFORGING);
    if (player->HasSpell(Area52CompanionTraining::Runeforging))
    {
        if (!hadRuneforging)
            player->LearnDefaultSkill(SKILL_RUNEFORGING, 0);
    }
    else if (hadRuneforging)
        player->SetSkill(SKILL_RUNEFORGING, 0, 0, 0);
    changed |= hadRuneforging != player->HasSkill(SKILL_RUNEFORGING);
    SpellLearningScope learning(player, wanted);
    for (auto child : managed)
    {
        bool const known = player->HasSpell(child);
        std::string const source = "core.freepick.companion." + std::to_string(child);
        auto const ownership = player->GetPlayerSetting(source, 0).value;
        if (wanted.contains(child))
        {
            if (!ownership)
                player->UpdatePlayerSetting(source, 0, known ? 2 : 1);
            if (!known)
                player->learnSpell(child);
        }
        else if (ownership == 1 && known)
            player->removeSpell(child, SPEC_MASK_ALL, false);
        changed |= known != player->HasSpell(child);
    }
    return changed;
}

void AppendClientConfig(AscensionClientConfig& config)
{
    if (!Active)
        return;
    constexpr char enabled[] = "CONFIG_CHARACTER_ADVANCEMENT_QUALITIES_ENABLED";
    std::erase_if(config.Booleans, [](auto const& pair)
        { return pair.first == "CONFIG_CHARACTER_ADVANCEMENT_QUALITIES_ENABLED"; });
    config.Booleans.emplace_back(enabled, true);
    constexpr char purge[] = "CONFIG_CHARACTER_ADVANCEMENT_HERO_ABILITY_TALENT_PURGE_ENABLED";
    std::erase_if(config.Booleans, [](auto const& pair)
        { return pair.first == "CONFIG_CHARACTER_ADVANCEMENT_HERO_ABILITY_TALENT_PURGE_ENABLED"; });
    config.Booleans.emplace_back(purge, true);
    config.Booleans.emplace_back("CONFIG_AREA52_FLAT_RUNE_RESETS", true);
    config.Booleans.emplace_back("CONFIG_AREA52_FREE_RESETS", true);
    constexpr std::array<char const*, 4> qualities = { "UNCOMMON", "RARE", "EPIC", "LEGENDARY" };
    for (char const* expansion : { "CLASSIC", "THE_BURNING_CRUSADE", "WRATH_OF_THE_LICH_KING" })
        for (std::size_t i = 0; i < qualities.size(); ++i)
        {
            std::string const key = std::string("CONFIG_CHARACTER_ADVANCEMENT_QUALITIES_MAX_") +
                qualities[i] + "_ABILITIES_" + expansion;
            std::erase_if(config.Integers, [&](auto const& pair) { return pair.first == key; });
            config.Integers.emplace_back(key, QualityLimits[i]);
        }
}

std::vector<KnownEntry> KnownEntries(Player const* player)
{
    std::vector<KnownEntry> entries;
    if (auto const* settings = player->FindPlayerSettings(SelectionSetting))
        for (auto const& setting : *settings)
        {
            std::uint32_t const id = setting.value / 10;
            std::uint32_t const rank = setting.value % 10;
            auto const found = Data.Entries.find(id);
            if (found == Data.Entries.end() || !rank || rank > found->second.Spells.size())
                continue;
            entries.push_back({ id, rank, rank, false, std::uint32_t(entries.size()) });
        }
    return entries;
}

std::uint32_t Investment(Player const* player, std::uint32_t classId, std::uint32_t tabId, bool talents)
{
    std::uint32_t total = 0;
    for (auto const& pick : KnownEntries(player))
    {
        auto const& entry = Data.Entries.at(pick.EntryId);
        if (classId == 1 || (entry.Class == classId && (tabId == 1 || entry.Tab == tabId)))
            total += (talents ? entry.TE : entry.AE) * pick.Rank;
    }
    return total;
}

Result PlanSelection(Player const* player, Area52Build::Entry const& plan, std::vector<KnownEntry>& wanted,
    bool retainExisting, std::uint32_t maximumLevel, bool learnSpells)
{
    if (!Applies(player))
        return { "CA_UPDATE_ENTRIES_UNKNOWN" };
    return Area52Build::Select(Data, plan, player->GetLevel(), wanted, KnownEntries(player), retainExisting, maximumLevel, learnSpells);
}

Result Apply(Player* player, std::vector<KnownEntry> const& requested, bool, bool specializationChange)
{
    auto const wanted = IncludeMemberMasteries(Data, requested);
    if (!Applies(player) || !player->IsInWorld())
        return { "CA_UPDATE_ENTRIES_UNKNOWN" };
    if (!player->IsAlive())
        return { "CA_UPDATE_ENTRIES_NOT_TRAVERSIBLE", "CA_LEARN_NOT_WHILE_DEAD" };
    if (player->IsInCombat())
        return { "CA_UPDATE_ENTRIES_NOT_TRAVERSIBLE", "CA_LEARN_NOT_IN_COMBAT" };
    if (player->InBattleground() || player->InArena())
        return { "CA_UPDATE_ENTRIES_NOT_TRAVERSIBLE", "CA_LEARN_NOT_IN_BATTLEGROUNDS" };
    auto const before = KnownEntries(player);
    Result const validated = Validate(Data, player->GetLevel(), wanted, specializationChange ? wanted : before);
    if (!validated)
        return validated;
    auto const oldSpells = SelectedSpells(before);
    auto const newSpells = SelectedSpells(wanted);
    SpellLearningScope learning(player, newSpells);
    for (auto const spell : newSpells)
        if (!sSpellMgr->GetSpellInfo(spell))
            return { "CA_UPDATE_ENTRIES_BAD_ENTRY", "CA_LEARN_BAD_ABILITY" };

    if (SameSelection(before, wanted))
    {
        if (SynchronizeTalentRanks(player) && !specializationChange)
            player->SaveToDB(false, false);
        return {};
    }
    if (!Area52Build::BeforeManualDraftChange(player))
        return { "CA_UPDATE_ENTRIES_UNKNOWN" };
    auto const actionSpells = AscensionRemovedSpellActionBars::Capture(player);
    RemoveSelectionBuffs(player, oldSpells, newSpells);
    auto const* settings = player->FindPlayerSettings(SelectionSetting);
    std::size_t const oldSize = settings ? settings->size() : 0;
    for (std::size_t index = 0; index < std::max(oldSize, wanted.size()); ++index)
        player->UpdatePlayerSetting(SelectionSetting, std::uint32_t(index), index < wanted.size() ?
            wanted[index].EntryId * 10 + wanted[index].Rank : 0);
    std::set<std::uint32_t> retainedRoots;
    for (auto spell : newSpells)
        retainedRoots.insert(sSpellMgr->GetFirstSpellInChain(spell));
    for (auto spell : oldSpells)
        if (!retainedRoots.contains(sSpellMgr->GetFirstSpellInChain(spell)))
        {
            std::set<std::uint32_t> visited;
            for (auto rank = sSpellMgr->GetNextSpellInChain(spell); rank && visited.insert(rank).second;
                rank = sSpellMgr->GetNextSpellInChain(rank))
                player->removeSpell(rank, SPEC_MASK_ALL, false);
        }
    for (auto const spell : oldSpells)
        if (!newSpells.count(spell))
            player->removeSpell(spell, SPEC_MASK_ALL, false);
    for (auto const& pick : wanted)
        for (std::size_t rank = 0; rank < pick.Rank; ++rank)
            player->learnSpell(Data.Entries.at(pick.EntryId).Spells[rank]);
    SynchronizeLinkedSpells(player);
    AscensionMysticEnchant::RefreshEquipped(player);
    AscensionRemovedSpellActionBars::Reconcile(player, actionSpells);
    if (!specializationChange)
        player->SaveToDB(false, false);
    return {};
}

Result RemoveMasteryEntry(Player* player, std::uint32_t entryId)
{
    if (!Applies(player) || !player->IsInWorld())
        return { "CA_UPDATE_ENTRIES_UNKNOWN" };
    std::vector<KnownEntry> wanted;
    auto const planned = PlanMasteryRemoval(Data, KnownEntries(player), entryId, wanted);
    if (!planned)
        return planned;
    return Apply(player, wanted);
}

Result Purge(Player* player, bool talents)
{
    if (!Applies(player) || !player->IsInWorld())
        return { "CA_UPDATE_ENTRIES_UNKNOWN" };
    auto wanted = KnownEntries(player);
    auto const before = wanted.size();
    std::erase_if(wanted, [&](KnownEntry const& pick)
        { return talents ? Data.Entries.at(pick.EntryId).TE != 0 : Data.Entries.at(pick.EntryId).AE != 0; });
    if (before == wanted.size())
        return { "CA_UPDATE_ENTRIES_BAD_ENTRY" };
    auto const result = Apply(player, wanted, false);
    if (!result)
    return result;
    Area52Build::PauseAutoLearnForReset(player);
    player->SaveToDB(false, false);
    return {};
}

std::vector<RankUpgrade> RankUpgrades(Player const* player)
{
    std::vector<RankUpgrade> upgrades;
    if (!Applies(player))
        return upgrades;
    std::set<uint32> roots;
    for (auto const& selected : KnownEntries(player))
    {
        auto const found = Data.Entries.find(selected.EntryId);
        if (found == Data.Entries.end())
            continue;
        auto const& entry = found->second;
        for (std::size_t index = 0; index < selected.Rank && index < entry.Spells.size(); ++index)
    {
            uint32 const spell = entry.Spells[index];
            std::set<uint32> granted = {spell};
            ExpandGrantedSpells(granted, false);
            if (entry.TE || !entry.AE)
                granted.erase(spell);
            roots.insert(granted.begin(), granted.end());
    }
    }
    for (auto const& grant : AscensionMysticEnchant::SpellGrants)
        if (AscensionMysticEnchant::GrantsActive(player, grant.Enchant))
            roots.insert(grant.Spell);
    std::set<uint32> offered;
    for (uint32 root : roots)
    {
        if (!player->HasSpell(root))
            continue;
        auto previous = root;
        std::set<uint32> visited;
        for (auto rank = sSpellMgr->GetNextSpellInChain(previous); rank && visited.insert(rank).second;
            previous = rank, rank = sSpellMgr->GetNextSpellInChain(rank))
            if (auto const* info = sSpellMgr->GetSpellInfo(rank); info && offered.insert(rank).second)
            {
                auto const* pistol = AscensionMysticEnchant::PistolRankGrant(rank);
                if (!pistol)
                    for (auto const& grant : AscensionMysticEnchant::SpellGrants)
                        if ((grant.Enchant == 978232 || grant.Enchant == 997082) && grant.Spell == rank)
                        {
                            pistol = &grant;
                            break;
                        }
                if (pistol && !AscensionMysticEnchant::ExactGrantPrerequisiteMet(*pistol,
                    [player](uint32 required) { return player->HasSpell(required); }))
                    continue;
                uint32 const levelSpell = pistol ? pistol->Requires : rank;
                SpellEntry const* client = sSpellStore.LookupEntry(levelSpell);
                SpellInfo const* levelInfo = sSpellMgr->GetSpellInfo(levelSpell);
                if (!client && !levelInfo)
                    continue;
                uint32 const level = Area52StewardSpellLevels::RequiredLevel(levelSpell,
                    client ? std::max(client->BaseLevel, client->SpellLevel) :
                    std::max(levelInfo->BaseLevel, levelInfo->SpellLevel));
                upgrades.push_back({rank, previous, level});
            }
    }
    return upgrades;
}

bool LearnRankUpgrade(Player* player, std::uint32_t spell, bool save)
{
    if (!Applies(player) || !player->IsInWorld() || !player->IsAlive())
        return false;
    for (auto const& rank : RankUpgrades(player))
        if (rank.Spell == spell && player->GetLevel() >= rank.Level &&
            player->HasSpell(rank.Previous) && !player->HasSpell(spell))
        {
            std::set<std::uint32_t> const authorized = {spell};
            SpellLearningScope learning(player, authorized);
            bool managed = false;
            for (auto const& grant : AscensionMysticEnchant::SpellGrants)
                if (sSpellMgr->GetFirstSpellInChain(spell) == grant.Spell &&
                    AscensionMysticEnchant::GrantsActive(player, grant.Enchant))
                {
                    AscensionMysticEnchant::SetGrantedSpell(player, grant.Enchant, spell, true);
                    managed = true;
                }
            if (!managed)
                player->learnSpell(spell);
            if (!player->HasSpell(spell))
                return false;
            if (save)
                player->SaveToDB(false, false);
    return true;
        }
    return false;
}

std::uint32_t LearnAvailableRanks(Player* player)
{
    std::uint32_t learned = 0;
    for (auto const& rank : RankUpgrades(player))
        learned += LearnRankUpgrade(player, rank.Spell, false) ? 1 : 0;
    if (learned)
        player->SaveToDB(false, false);
    return learned;
}

namespace
{
constexpr char ActiveSlotSetting[] = "core.area52.spec.active";
constexpr char ActiveBuildSetting[] = "core.area52.active_build";
constexpr char PendingBarsKey[] = "area52.specialization.pending_bars";

struct PendingBars : DataMap::Base
{
    std::uint32_t Slot = 0;
    std::map<std::uint8_t, std::uint32_t> Buttons;
    std::chrono::steady_clock::time_point Expires;
};

void RestoreDelayedAction(Player* player, std::uint32_t spell)
{
    auto* pending = player->CustomData.Get<PendingBars>(PendingBarsKey);
    if (!pending || pending->Slot != ActiveSpecialization(player))
        return;
    if (std::chrono::steady_clock::now() >= pending->Expires)
    {
        pending->Buttons.clear();
        return;
    }
    bool changed = false;
    std::erase_if(pending->Buttons, [&](auto const& button)
    {
        if (button.second != spell)
            return false;
        if (!player->GetActionButton(button.first) && player->HasSpell(spell))
        {
            player->addActionButton(button.first, spell, ACTION_BUTTON_SPELL);
            changed = true;
        }
        return true;
    });
    if (changed)
        player->SendActionButtons(1);
}

std::string SlotSetting(std::uint32_t slot, char const* suffix)
{
    return "core.area52.spec." + std::to_string(slot) + suffix;
}

void StoreValues(Player* player, std::string const& key, std::vector<std::uint32_t> const& values)
{
    auto const* old = player->FindPlayerSettings(key);
    std::size_t const count = std::max(values.size(), old ? old->size() : 0);
    for (std::size_t i = 0; i < count; ++i)
        player->UpdatePlayerSetting(key, std::uint32_t(i), i < values.size() ? values[i] : 0);
}

std::vector<std::uint32_t> ReadValues(Player const* player, std::string const& key)
{
    std::vector<std::uint32_t> values;
    if (auto const* saved = player->FindPlayerSettings(key))
        for (auto const& field : *saved)
            values.push_back(field.value);
    return values;
}

void StoreSlot(Player* player, std::uint32_t index)
{
    StoreValues(player, SlotSetting(index, ".entries"), ReadValues(player, SelectionSetting));
    StoreValues(player, SlotSetting(index, ".active_build"), ReadValues(player, ActiveBuildSetting));
    std::vector<std::uint32_t> bars;
    for (std::uint8_t button = 0; button < MAX_ACTION_BUTTONS; ++button)
    {
        auto const* action = player->GetActionButton(button);
        bars.push_back(action ? action->packedData : 0);
    }
    StoreValues(player, SlotSetting(index, ".bars"), bars);
    auto roots = SelectedSpells(KnownEntries(player));
    ExpandGrantedSpells(roots, true);
    std::vector<std::uint32_t> ranks;
    for (auto spell : roots)
        if (player->HasSpell(spell))
            ranks.push_back(spell);
    StoreValues(player, SlotSetting(index, ".ranks"), ranks);
}

class SpecializationSwap final : public SpellScript
{
    PrepareSpellScript(SpecializationSwap);
    std::uint32_t Index = 0;

    bool Load() override
    {
        auto const found = std::find(SpecializationSpells.begin(), SpecializationSpells.end(), GetSpellInfo()->Id);
        if (!Applies(GetCaster()->ToPlayer()) || found == SpecializationSpells.end())
            return false;
        Index = std::uint32_t(found - SpecializationSpells.begin());
        return true;
    }

    SpellCastResult Check()
    {
        Player* player = GetCaster()->ToPlayer();
        if (!player->HasSpell(SpecializationSpells[Index]))
            return SPELL_FAILED_NOT_KNOWN;
        if (player->IsInCombat())
            return SPELL_FAILED_AFFECTING_COMBAT;
        if (player->InBattleground() || player->InArena() || !Area52Build::CanSwitchSpecialization(player))
            return SPELL_FAILED_NOT_HERE;
        return SPELL_CAST_OK;
    }

    void Switch(SpellEffIndex effect)
    {
        PreventHitDefaultEffect(effect);
        std::string error;
        Player* player = GetCaster()->ToPlayer();
        if (!SwitchSpecialization(player, Index, error))
            ChatHandler(player->GetSession()).SendSysMessage(error);
    }

    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(SpecializationSwap::Check);
        OnEffectHitTarget += SpellEffectFn(SpecializationSwap::Switch, EFFECT_0, SPELL_EFFECT_TALENT_SPEC_SELECT);
    }
};

class SpecializationPlayer final : public PlayerScript
{
public:
    SpecializationPlayer() : PlayerScript("Area52SpecializationPlayer",
        { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEARN_SPELL }) { }
    void OnPlayerLearnSpell(Player* player, std::uint32_t spell) override
    {
        if (Applies(player))
            RestoreDelayedAction(player, spell);
    }
    void OnPlayerLogin(Player* player) override
    {
        if (Applies(player) && !player->HasSpell(SpecializationSpells[0]))
        {
            std::set<std::uint32_t> const spells{SpecializationSpells[0]};
            SpellLearningScope learning(player, spells);
            player->learnSpell(SpecializationSpells[0]);
        }
    }
};
}

std::uint32_t ActiveSpecialization(Player const* player)
{
    auto const* stored = player->FindPlayerSettings(ActiveSlotSetting);
    auto const slot = stored && !stored->empty() ? (*stored)[0].value : 0;
    return slot < SpecializationSpells.size() ? slot : 0;
}

bool SwitchSpecialization(Player* player, std::uint32_t index, std::string& error)
{
    if (!Applies(player) || index >= SpecializationSpells.size() || !player->HasSpell(SpecializationSpells[index]))
    {
        error = "That specialization is not unlocked.";
        return false;
    }
    if (!player->IsInWorld() || !player->FindMap() || !player->IsAlive() || player->IsInCombat()
        || player->InBattleground() || player->InArena() || player->IsBeingTeleported()
        || player->isMoving() || !Area52Build::CanSwitchSpecialization(player))
    {
        error = "You cannot change specializations right now.";
        return false;
    }
    auto const previous = ActiveSpecialization(player);
    error = AscensionSpecializationSwitchRefusal(player, previous + 1u, index + 1u);
    if (!error.empty())
        return false;
    if (index == previous)
        return true;
    std::vector<KnownEntry> wanted;
    for (auto value : ReadValues(player, SlotSetting(index, ".entries")))
        if (value)
            wanted.push_back({value / 10, value % 10, value % 10, false, std::uint32_t(wanted.size())});
    auto result = Validate(Data, player->GetLevel(), wanted, wanted);
    if (!result)
    {
        error = "The saved specialization is not eligible at your current level or with the current rules.";
        return false;
    }
    if (!Area52Build::BeforeManualDraftChange(player))
    {
        error = "The active Draft cannot be left right now.";
        return false;
    }
    StoreSlot(player, previous);
    result = Apply(player, wanted, false, true);
    if (!result)
    {
        error = "The saved specialization could not be restored.";
        return false;
    }
    if (Pet* pet = player->GetPet())
        player->RemovePet(pet, PET_SAVE_NOT_IN_SLOT);
    player->ClearAllReactives();
    player->UnsummonAllTotems();
    player->RemoveAllControlled();
<<<<<<<< HEAD:src/server/coa/AscensionRealmFreepick.cpp
    {
        Player::ActionButtonsBatchScope actionBarBatch(player);
        ClearActionBars(player);
        Store(player, next.Entries());
        player->UpdatePlayerSetting(ACTIVE_SPECIALIZATION_SETTING, 0, index);
        SyncSpells(player, before, next.Entries(), false);
        RestoreActionBars(player, index);
        player->SaveToDB(false, false);
    }
    SendSpecializationState(player);
    LOG_INFO("coa", "{} switched free-pick specialization {} -> {} ({} entries)", player->GetName(), previous + 1,
        index + 1, next.Entries().size());
    return true;
}

class spell_ascension_freepick_specialization_swap : public SpellScript
{
    PrepareSpellScript(spell_ascension_freepick_specialization_swap);

    std::uint32_t _index = 0;

    bool Load() override
    {
        Player* player = GetCaster()->ToPlayer();
        auto const& spells = AscensionWildcard::SPECIALIZATION_SWAP_SPELLS;
        auto const found = std::find(spells.begin(), spells.end(), GetSpellInfo()->Id);
        if (!player || !HasFreepickBuild(player) || found == spells.end())
            return false;
        _index = std::uint32_t(found - spells.begin());
        return true;
    }

    SpellCastResult CheckSpecialization()
    {
        Player* player = GetCaster()->ToPlayer();
        if (!player->HasSpell(AscensionWildcard::SPECIALIZATION_SWAP_SPELLS[_index]))
            return SPELL_FAILED_NOT_KNOWN;
        if (player->IsInCombat())
            return SPELL_FAILED_AFFECTING_COMBAT;
        return SPELL_CAST_OK;
    }

    void Switch(SpellEffIndex effIndex)
    {
        PreventHitDefaultEffect(effIndex);
        Player* player = GetCaster()->ToPlayer();
        std::string error;
        if (!SwitchSpecialization(player, _index, error))
        {
            ChatHandler(player->GetSession()).SendSysMessage(error);
            SendSpecializationState(player);
        }
    }

    void Register() override
    {
        OnCheckCast += SpellCheckCastFn(spell_ascension_freepick_specialization_swap::CheckSpecialization);
        OnEffectHitTarget += SpellEffectFn(spell_ascension_freepick_specialization_swap::Switch, EFFECT_0,
            SPELL_EFFECT_TALENT_SPEC_SELECT);
    }
};

void Synchronize(Player* player)
{
    if (!HasFreepickBuild(player))
        return;
    if (player->GetActiveSpec())
        player->ActivateSpec(0);
    if (!player->HasSpell(AscensionWildcard::SPECIALIZATION_SWAP_SPELLS[0]))
        player->learnSpell(AscensionWildcard::SPECIALIZATION_SWAP_SPELLS[0]);
    std::vector<Entry> const stored = StoredEntries(player);
    Build build(Loaded, CurrentRealm, player->GetLevel(), stored, player->getClass());
    if (build.AutoLearn(UnitRules(player)))
        Store(player, build.Entries());
    SyncSpells(player, stored, build.Entries());
}

std::array<bool, 5> RealmGates()
{
    Realm const realm = ReadRealm();
    return { realm.Live, realm.Seasonal, realm.League, realm.Ptr, realm.Development };
}

std::uint32_t InvestedEssence(Player const* player, std::uint32_t classType, std::uint32_t tab, bool talent)
{
    constexpr std::uint32_t WHOLE = 1;
    if (!HasFreepickBuild(player))
        return 0;
    Build const build(Loaded, CurrentRealm, player->GetLevel(), StoredEntries(player), player->getClass());
    if (classType == WHOLE)
        return talent ? build.GlobalTE(0) : build.GlobalAE(0);
    if (tab == WHOLE)
        return talent ? build.ClassTE(classType, 0) : build.ClassAE(classType, 0);
    return talent ? build.TabTE(classType, tab, 0) : build.TabAE(classType, tab, 0);
}

constexpr std::array<uint32, 1> SKILL_COMPANION_SPELLS = { 56815 };

void LearnSkillCompanions(Player* player, uint32 spellId)
{
    SpellInfo const* spellInfo = sSpellMgr->GetSpellInfo(spellId);
    if (!spellInfo)
        return;
    SkillLineAbilityMapBounds const bounds = sSpellMgr->GetSkillLineAbilityMapBounds(spellId);
    for (auto itr = bounds.first; itr != bounds.second; ++itr)
    {
        uint32 const skill = itr->second->SkillLine;
        if (player->HasSkill(skill))
            continue;
        for (SkillLineAbilityEntry const* ability : GetSkillLineAbilitiesBySkillLine(skill))
        {
            if (ability->Spell == spellId || ability->AcquireMethod != SKILL_LINE_ABILITY_LEARNED_ON_SKILL_LEARN ||
                player->HasSpell(ability->Spell))
                continue;
            SpellInfo const* companion = sSpellMgr->GetSpellInfo(ability->Spell);
            if (companion && std::string_view(companion->SpellName[0]) == spellInfo->SpellName[0])
                player->learnSpell(ability->Spell);
        }
    }
}

class AscensionFreepickPlayer final : public PlayerScript
{
public:
    AscensionFreepickPlayer() : PlayerScript("AscensionFreepickPlayer", { PLAYERHOOK_ON_LOGIN, PLAYERHOOK_ON_LEARN_SPELL })
    { }

    void OnPlayerLogin(Player* player) override
    {
        Synchronize(player);
        for (uint32 spellId : SKILL_COMPANION_SPELLS)
            if (player->HasSpell(spellId))
                LearnSkillCompanions(player, spellId);
    }

    void OnPlayerLearnSpell(Player* player, uint32 spellId) override
    {
        LearnSkillCompanions(player, spellId);
    }
};

class AscensionFreepickWorld final : public WorldScript
{
public:
    AscensionFreepickWorld() : WorldScript("AscensionFreepickWorld", { WORLDHOOK_ON_STARTUP }) { }

    void OnStartup() override
    {
        CurrentRealm = ReadRealm();
        Classless = sConfigMgr->GetOption<std::string>("CoA.ClassModel", "coa") == "hero";
        Reborn = CurrentRealm.WarcraftReborn;
        MysticAltars = (Classless || Reborn) &&
            !AscensionWildcard::PlaysWildcard(sConfigMgr->GetOption<std::string>("CoAChallenges.GameModes.Realm", ""));
        if (CurrentRealm.ConquestOfAzeroth)
            sGameEventMgr->StartInternalEvent(COA_CLASS_TRAINERS_EVENT);
        if ((Classless || Reborn) && !LoadCatalog(Loaded))
            LOG_ERROR("coa", "Free-pick Character Advancement is unavailable: its client DBCs did not load");
    }
};

class AscensionFreepickCommands final : public CommandScript
{
public:
    AscensionFreepickCommands() : CommandScript("AscensionFreepickCommands") { }

    Acore::ChatCommands::ChatCommandTable GetCommands() const override
    {
        using namespace Acore::ChatCommands;
        static ChatCommandTable playerTable = {
            { "addentry", HandleAddEntry, SEC_GAMEMASTER, Console::Yes },
            { "removeentry", HandleRemoveEntry, SEC_GAMEMASTER, Console::Yes },
        };
        static ChatCommandTable advancementTable = {
            { "player", playerTable },
        };
        static ChatCommandTable commandTable = {
            { "ca2", advancementTable },
        };
        return commandTable;
    }

    static bool HandleAddEntry(ChatHandler* handler, Acore::ChatCommands::PlayerIdentifier target, uint32 entryId)
    {
        return SetEntry(handler, target, entryId, true);
    }

    static bool HandleRemoveEntry(ChatHandler* handler, Acore::ChatCommands::PlayerIdentifier target, uint32 entryId)
    {
        return SetEntry(handler, target, entryId, false);
    }

    static bool SetEntry(ChatHandler* handler, Acore::ChatCommands::PlayerIdentifier const& target, uint32 entryId,
        bool learn)
    {
        Player* player = target.GetConnectedPlayer();
        if (!player)
        {
            handler->SendErrorMessage("{} must be online.", target.GetName());
            return false;
        }
        std::string error;
        if (!GmSetEntry(player, entryId, learn, error))
        {
            handler->SendErrorMessage("Entry {}: {}", entryId, error);
            return false;
        }
        handler->PSendSysMessage("{} entry {} for {}.", learn ? "Learned" : "Unlearned", entryId, player->GetName());
        return true;
    }
};
}

void ApplyAscensionPathPassiveContract(SpellInfo* spellInfo)
{
    constexpr int32 TWO_HANDED_WEAPONS = 0x1562;
    constexpr int32 ONE_HANDED_MELEE_WEAPONS = 0xA091;
    constexpr uint32 AGILE_STRIKES = 986201;
    switch (spellInfo->Id)
    {
        case 986202: case 986200: case 92839: case 92842: case 129245:
            spellInfo->EquippedItemClass = ITEM_CLASS_WEAPON;
            spellInfo->EquippedItemSubClassMask = TWO_HANDED_WEAPONS;
            break;
        case 986203: case AGILE_STRIKES: case 92840: case 92843: case 129246:
            spellInfo->EquippedItemClass = ITEM_CLASS_WEAPON;
            spellInfo->EquippedItemSubClassMask = ONE_HANDED_MELEE_WEAPONS;
            break;
        default:
            return;
    }
    if (spellInfo->Id != AGILE_STRIKES)
        return;
    SpellEffectInfo& cost = spellInfo->Effects[EFFECT_0];
    if (cost.ApplyAuraName != SPELL_AURA_DUMMY)
    {
        LOG_ERROR("coa", "Skipped unexpected Agile Strikes record {}", spellInfo->Id);
        return;
    }
    cost.ApplyAuraName = SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT;
    cost.MiscValue = SPELL_SCHOOL_MASK_NORMAL;
    cost.BasePoints = -9;
}

========
    player->UpdatePlayerSetting(ActiveSlotSetting, 0, index);
    StoreValues(player, ActiveBuildSetting, ReadValues(player, SlotSetting(index, ".active_build")));
    auto ranks = SelectedSpells(wanted);
    ExpandGrantedSpells(ranks, true);
    SpellLearningScope learning(player, ranks);
    for (auto spell : ReadValues(player, SlotSetting(index, ".ranks")))
        if (ranks.contains(spell))
            if (auto const* info = sSpellMgr->GetSpellInfo(spell); info && info->SpellLevel <= player->GetLevel())
                player->learnSpell(spell);
    auto const bars = ReadValues(player, SlotSetting(index, ".bars"));
    auto* pending = player->CustomData.GetDefault<PendingBars>(PendingBarsKey);
    pending->Slot = index;
    pending->Buttons.clear();
    pending->Expires = std::chrono::steady_clock::now() + std::chrono::seconds(10);
    for (std::uint8_t button = 0; button < MAX_ACTION_BUTTONS; ++button)
    {
        player->removeActionButton(button);
        if (button < bars.size() && bars[button])
        {
            player->addActionButton(button, ACTION_BUTTON_ACTION(bars[button]),
                std::uint8_t(ACTION_BUTTON_TYPE(bars[button])));
            if (ACTION_BUTTON_TYPE(bars[button]) == ACTION_BUTTON_SPELL &&
                !player->HasSpell(ACTION_BUTTON_ACTION(bars[button])))
                pending->Buttons[button] = ACTION_BUTTON_ACTION(bars[button]);
        }
    }
    player->SaveToDB(false, false);
    SendArea52Specialization(player);
    Area52Build::RestoreSpecialization(player);
    player->SendActionButtons(1);
    return true;
}

>>>>>>>> refs/prreview/144:src/server/coa/AscensionFreepick.cpp
namespace
{
class spell_ascension_ghostly_strike : public SpellScript
{
    PrepareSpellScript(spell_ascension_ghostly_strike);

    bool Load() override { return AscensionFreePick::Enabled() && GetCaster()->IsPlayer(); }

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({965819, 865819});
    }

    void Defend(SpellEffIndex)
    {
        Player* player = GetCaster()->ToPlayer();
        if (!player)
            return;
        Item const* weapon = player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_MAINHAND);
        bool const twoHanded = weapon && weapon->GetTemplate()->InventoryType == INVTYPE_2HWEAPON &&
            !player->GetItemByPos(INVENTORY_SLOT_BAG_0, EQUIPMENT_SLOT_OFFHAND);
        player->RemoveAurasDueToSpell(twoHanded ? 965819 : 865819, player->GetGUID());
        player->CastSpell(player, twoHanded ? 865819 : 965819, TRIGGERED_FULL_MASK);
    }

    void Register() override
    {
        OnEffectHitTarget += SpellEffectFn(spell_ascension_ghostly_strike::Defend, EFFECT_1, SPELL_EFFECT_DUMMY);
    }
};

class area52_carnage_talent_helpers : public UnitScript
{
    static bool Relevant(Player const* player, uint32 spell)
    {
        uint32 const root = sSpellMgr->GetFirstSpellInChain(spell);
        return root == 16947 || root == 16929 || root == 33853 || root == 17003 || root == 768 ||
            player->MatchesSpellInteraction(spell, 5217) || player->MatchesSpellInteraction(spell, 5229) ||
            player->MatchesSpellInteraction(spell, 5487) || player->MatchesSpellInteraction(spell, 9634);
    }
public:
    area52_carnage_talent_helpers() : UnitScript("area52_carnage_talent_helpers", true,
        {UNITHOOK_ON_AURA_APPLY, UNITHOOK_ON_AURA_REMOVE}) { }
    void OnAuraApply(Unit* unit, Aura* aura) override
    {
        Player* player = unit ? unit->ToPlayer() : nullptr;
        if (player && aura && aura->GetCasterGUID() == player->GetGUID() && Relevant(player, aura->GetId()))
            AscensionFreePick::SynchronizeCarnageTalentHelpers(player, 0);
    }
    void OnAuraRemove(Unit* unit, AuraApplication* application, AuraRemoveMode) override
    {
        Player* player = unit ? unit->ToPlayer() : nullptr;
        Aura const* aura = application ? application->GetBase() : nullptr;
        if (player && aura && aura->GetCasterGUID() == player->GetGUID() && Relevant(player, aura->GetId()))
            AscensionFreePick::SynchronizeCarnageTalentHelpers(player, aura->GetId());
    }
};

class area52_steward_moonfury_aura : public UnitScript
{
public:
    area52_steward_moonfury_aura() : UnitScript("area52_steward_moonfury_aura", {UNITHOOK_ON_AURA_REMOVE}) { }

    void OnAuraRemove(Unit*, AuraApplication* application, AuraRemoveMode mode) override
    {
        Aura* aura = application ? application->GetBase() : nullptr;
        Player* player = aura && aura->GetCaster() ? aura->GetCaster()->ToPlayer() : nullptr;
        if (mode == AURA_REMOVE_BY_ENEMY_SPELL && player && AscensionFreePick::Applies(player) &&
            player->HasAura(16899) && player->MatchesSpellInteraction(aura->GetId(), 8921))
            player->CastSpell(player, 16900, true);
    }
};

class area52_steward_moonfury_cast : public AllSpellScript
{
public:
    area52_steward_moonfury_cast() : AllSpellScript("area52_steward_moonfury_cast",
        {ALLSPELLHOOK_ON_BEFORE_EFFECTS, ALLSPELLHOOK_ON_CRIT_CHANCE, ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || !player || !AscensionFreePick::Applies(player) || !info ||
            !player->HasAura(16899) || !player->HasAura(16900) ||
            !player->MatchesSpellInteraction(info->Id, 8921))
            return;
        spell->m_area52MoonfuryUsed = true;
        player->RemoveAurasDueToSpell(16900, player->GetGUID());
    }

    void OnSpellCritChance(Spell* spell, Unit*, float& chance) override
    {
        if (spell && spell->m_area52MoonfuryUsed)
            chance = std::max(chance, 100.0f);
    }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !target || !spell->m_area52MoonfuryUsed || miss != SPELL_MISS_NONE)
            return;
        uint32 learned = 0;
        std::set<uint32> visited;
        for (uint32 rank = 5570; rank && visited.insert(rank).second; rank = sSpellMgr->GetNextSpellInChain(rank))
            if (player->HasSpell(rank))
                learned = rank;
        if (learned)
            player->CastSpell(target, player->GetCastReplacement(learned), true);
    }
};

class area52_steward_wrath : public AllSpellScript
{
public:
    area52_steward_wrath() : AllSpellScript("area52_steward_wrath", {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit*, uint8 miss, uint32 damage, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) || miss != SPELL_MISS_NONE || !damage ||
            !player->HasAura(33605) || !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 5176) ||
            spell->m_area52WrathCenariusUsed)
            return;
        spell->m_area52WrathCenariusUsed = true;
        player->ModifySpellCooldown(player->GetCastReplacement(954523), -1000);
        if (Aura* grace = player->GetAura(16886, player->GetGUID()); grace && grace->GetDuration() > 0)
        {
            int32 const duration = int32(std::min<int64>(int64(grace->GetDuration()) + 1000,
                std::numeric_limits<int32>::max()));
            grace->SetMaxDuration(std::max(grace->GetMaxDuration(), duration));
            grace->SetDuration(duration);
        }
    }
};

class area52_steward_improved_moonfire final : public AllSpellScript
{
public:
    area52_steward_improved_moonfire() : AllSpellScript("area52_steward_improved_moonfire", {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool critical) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !target || miss != SPELL_MISS_NONE || !damage || !critical ||
            !player->HasAura(816823) || !(spell->GetSpellInfo()->GetSchoolMask() & SPELL_SCHOOL_MASK_ARCANE) ||
            player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 888920) || player->HasSpellCooldown(888920))
            return;
        bool moonfire = false;
        for (auto const& [id, application] : target->GetAppliedAuras())
            if (Aura const* aura = application->GetBase(); aura && aura->GetCasterGUID() == player->GetGUID() &&
                player->MatchesSpellInteraction(aura->GetId(), 8921))
            {
                moonfire = true;
                break;
            }
        if (!moonfire)
            return;
        player->AddSpellCooldown(888920, 0, 1500);
        player->CastSpell(target, 888920, true);
    }
};

class area52_steward_capstones : public AllSpellScript
{
public:
    area52_steward_capstones() : AllSpellScript("area52_steward_capstones",
        {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32 healing, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!player || !AscensionFreePick::Applies(player) || !target || miss != SPELL_MISS_NONE)
            return;
        if (player->HasAura(811255) && player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 2139) &&
            player->IsValidAttackTarget(target, spell->GetSpellInfo()))
            player->CastSpell(target, 55021, true);
        SpellInfo const* info = spell->GetSpellInfo();
        if (player->HasAura(31839) &&
            (player->MatchesSpellInteraction(info->Id, 25912) ||
                player->MatchesSpellInteraction(info->Id, 25914) ||
                (player->MatchesSpellInteraction(info->Id, 20473) && info->IsCritCapable())))
            player->CastSpell(target, healing || (!damage && player->IsFriendlyTo(target)) ? 831842 : 831841, true);
    }
};

class spell_area52_improved_riposte : public SpellScript
{
    PrepareSpellScript(spell_area52_improved_riposte);

    bool Load() override { return AscensionFreePick::Enabled() && GetCaster()->IsPlayer(); }

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({14278, 13713, 13853, 13854, 965835, 965836, 965837});
    }

    void ReduceCooldown()
    {
        Player* player = GetCaster()->ToPlayer();
        if (!player || GetSpell()->IsTriggered())
            return;
        uint32 helper = player->HasAura(13854) ? 965837 :
            player->HasAura(13853) ? 965836 : player->HasAura(13713) ? 965835 : 0;
        if (helper && roll_chance_i(sSpellMgr->AssertSpellInfo(helper)->ProcChance))
            player->ModifySpellCooldown(14278, -3000);
    }

    void Register() override
    {
        AfterCast += SpellCastFn(spell_area52_improved_riposte::ReduceCooldown);
    }
};

}

#include "Area52PrestigeReset.inc"

void RegisterSpecializations()
{
    AscensionPrestigeReset::Area52 = &PrestigeResetHandler;
    RegisterSpellScriptWithArgs(SpecializationSwap, "spell_area52_specialization_swap");
    new SpecializationPlayer();
    new area52_steward_improved_moonfire();
    new area52_steward_capstones();
    new area52_steward_wrath();
    new area52_steward_moonfury_aura();
    new area52_carnage_talent_helpers();
    new area52_steward_moonfury_cast();
    RegisterSpellScript(spell_area52_improved_riposte);
    RegisterSpellScript(spell_ascension_ghostly_strike);
}
}
