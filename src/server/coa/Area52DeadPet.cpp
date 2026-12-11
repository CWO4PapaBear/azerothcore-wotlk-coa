/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#include "Area52DeadPet.h"
#include "Area52DraftPet.h"
#include "AscensionFreePick.h"
#include "AscensionTamingData.h"
#include "DatabaseEnv.h"
#include "ObjectMgr.h"
#include "Pet.h"
#include "Player.h"
#include <algorithm>
#include <set>

namespace Area52DeadPet
{
namespace
{
constexpr char Pending[] = "core.area52.pet_control_cleanup";

bool Unauthorized(Player* player, std::uint32_t entry, PetType type)
{
    if (type != HUNTER_PET)
        return false;
    auto const* creature = sObjectMgr->GetCreatureTemplate(entry);
    if (!creature)
        return false;
    bool managed = false;
    for (auto const& call : AscensionTaming::FAMILY_CALLS)
        if (call.Kind == creature->type)
        {
            managed = true;
            if (player->HasActiveSpell(call.SpellId))
                return false;
        }
    return managed;
}
}

void Queue(Player* player)
{
    if (AscensionFreePick::Applies(player))
        player->UpdatePlayerSetting(Pending, 0, 1);
}

bool Process(Player* player)
{
    if (!AscensionFreePick::Applies(player) || !player->GetPlayerSetting(Pending, 0).value)
        return true;
    auto* stable = player->GetPetStable();
    auto* active = player->GetPet();
    if (!player->IsInWorld() || player->IsInCombat() || Area52DraftPetBusy(player) || !stable || (active && active->isBeingLoaded()))
        return false;
    std::set<std::uint32_t> removed;
    auto collect = [&](PetStable::PetInfo const& pet)
    {
        if (Unauthorized(player, pet.CreatureId, pet.Type))
            removed.insert(pet.PetNumber);
    };
    if (stable->CurrentPet)
        collect(*stable->CurrentPet);
    for (auto const& pet : stable->StabledPets)
        if (pet)
            collect(*pet);
    for (auto const& pet : stable->UnslottedPets)
        collect(pet);
    if (active && Unauthorized(player, active->GetEntry(), active->getPetType()))
        removed.insert(active->GetCharmInfo()->GetPetNumber());
    if (!removed.empty())
    {
        auto transaction = CharacterDatabase.BeginTransaction();
        for (auto number : removed)
            Pet::DeleteFromDB(number, transaction);
        if (!CharacterDatabase.AsyncCommitTransaction(transaction).m_future.get())
            return false;
        if (active && removed.contains(active->GetCharmInfo()->GetPetNumber()))
            player->RemovePet(active, PET_SAVE_AS_DELETED, false, CharacterDatabase.BeginTransaction());
        if (stable->CurrentPet && removed.contains(stable->CurrentPet->PetNumber))
            stable->CurrentPet.reset();
        for (auto& pet : stable->StabledPets)
            if (pet && removed.contains(pet->PetNumber))
                pet.reset();
        std::erase_if(stable->UnslottedPets, [&](auto const& pet) { return removed.contains(pet.PetNumber); });
        if (removed.contains(player->GetTemporaryUnsummonedPetNumber()))
            player->SetTemporaryUnsummonedPetNumber(0);
    }
    player->UpdatePlayerSetting(Pending, 0, 0);
    return true;
}
}
