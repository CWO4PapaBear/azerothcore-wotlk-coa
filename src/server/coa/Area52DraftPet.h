#ifndef AREA52_DRAFT_PET_H
#define AREA52_DRAFT_PET_H
#include <cstdint>
class Pet;
class Player;
bool Area52DraftPetSavePending(Pet const* pet);
bool Area52DraftPetTracked(Pet const* pet);
bool Area52WardrobePetReserved(Player const* player, std::uint32_t number);
bool Area52DraftPetBusy(Player const* player);
bool Area52DraftPetAuthorized(Player const* player, std::uint32_t number);
void UpdateArea52DraftPet(Player* player);
bool PrepareArea52DraftPetCall(Player* player);
bool SummonArea52DraftPet(Player* player, std::uint32_t spellId, std::uint32_t kind);
bool SelectArea52DraftBeast(Player* player, std::uint32_t entry);
bool Area52DraftOffersBeast(Player* player, std::uint32_t entry);
std::uint32_t ActiveArea52DraftBeast(Player* player);
bool Area52DraftPetRewardReady(Player* player, std::uint64_t build, std::uint32_t revision,
    std::uint32_t& number, std::uint32_t& entry);
void SetArea52DraftPetClaimPending(Player* player, bool pending);
void ConfirmArea52DraftPetReward(Player* player, std::uint64_t build, std::uint32_t revision);
#endif
