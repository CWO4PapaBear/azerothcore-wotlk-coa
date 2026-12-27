#include "CoaLegendaryPets.h"
#include "CoaLegendaryClasses.h"

#include "DBCStores.h"
#include "Log.h"
#include "ObjectMgr.h"
#include "Pet.h"
#include "Player.h"
#include "SpellMgr.h"
#include <array>
#include <set>
#if __has_include("AscensionFreePick.h")
#include "AscensionFreePick.h"
#endif

namespace
{
constexpr uint8 HeroClass = 10;
constexpr int32 FerocityTalents = 0;

// Call Pet, Dismiss Pet, Revive Pet.
std::set<uint32> const PetCommands = { 883, 2641, 982 };

bool EligibleCompanion(CreatureTemplate const* creature, uint32 entry, Player* bot)
{
    if (!creature || !creature->IsTameable(false))
        return false;
    CreatureFamilyEntry const* family = sCreatureFamilyStore.LookupEntry(creature->family);
    // White Walker uses the same Ice Elemental starter as Featured Cryotherapist.
    bool const iceStarter = entry == 11783 && creature->family == 306 && (bot->HasAura(978202) || bot->HasAura(86576));
    return family && (family->petTalentType == FerocityTalents || iceStarter);
}

// Free Pick refuses spells that no pick grants; the scope lets these through, as the core does for its own grants.
void TeachPetCommands(Player* bot)
{
#if __has_include("AscensionFreePick.h")
    AscensionFreePick::SpellLearningScope learning(bot, PetCommands);
#endif
    for (uint32 spell : PetCommands)
        if (!bot->HasSpell(spell) && sSpellMgr->GetSpellInfo(spell))
            bot->learnSpell(spell);
}
}  // namespace

uint32 CoaLegendaryPetEntry(Player* bot)
{
    if (!bot || bot->getClass() != HeroClass)
        return 0;
    for (CoaLegendaryClass const& legendaryClass : CoaLegendaryClasses())
        if (legendaryClass.pet && bot->HasAura(legendaryClass.legendary))
            return legendaryClass.pet;
    return 0;
}

bool CoaLegendaryPetCommand(uint32 spell) { return PetCommands.contains(spell); }

Pet* CoaCreateLegendaryPet(Player* bot)
{
    uint32 const entry = CoaLegendaryPetEntry(bot);
    if (!entry)
        return nullptr;

    TeachPetCommands(bot);
    CreatureTemplate const* creature = sObjectMgr->GetCreatureTemplate(entry);
    if (!EligibleCompanion(creature, entry, bot))
    {
        LOG_ERROR("playerbots", "Legendary pet {} of bot {} is not an eligible Legendary companion", entry,
                  bot->GetName());
        return nullptr;
    }

    if (bot->GetPetStable() && bot->GetPetStable()->CurrentPet)
        return nullptr;

    Pet* pet = bot->CreateTamedPetFrom(entry, 0);
    if (!pet)
        return nullptr;

    pet->SetUInt32Value(UNIT_FIELD_LEVEL, bot->GetLevel());
    pet->GetMap()->AddToMap(pet->ToCreature());
    bot->SetMinion(pet, true);
    pet->InitTalentForLevel();
    pet->InitStatsForLevel(bot->GetLevel());
    pet->SetPower(POWER_HAPPINESS, pet->GetMaxPower(POWER_HAPPINESS));
    pet->SetHealth(pet->GetMaxHealth());
    pet->SavePetToDB(PET_SAVE_AS_CURRENT);
    bot->PetSpellInitialize();

    for (auto const& [spellId, spell] : pet->m_spells)
        if (spell.state != PETSPELL_REMOVED)
            if (SpellInfo const* info = sSpellMgr->GetSpellInfo(spellId); info && !info->IsPassive())
                pet->ToggleAutocast(info, true);
    return pet;
}
