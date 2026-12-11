#include "Area52FeaturedPets.h"
#include <cassert>
#include <string>
int main()
{
    std::uint32_t pet=999;
    assert(Area52Build::ReadFeaturedCombatPet("", UINT32_MAX, false, pet) && pet==UINT32_MAX);
    assert(Area52Build::ReadFeaturedCombatPet("", UINT32_MAX, true, pet) && pet==0);
    for (auto value : {0u, UINT32_MAX,1042u,24747u,35189u,6554u})
    {
        std::string text="###AREA52_FEATURED_COMBAT_PET\n1:"+std::to_string(value);
        assert(Area52Build::ReadFeaturedCombatPet(text,0,true,pet) && pet==value);
        assert(!Area52Build::ReadFeaturedCombatPet(text+"\n"+text,0,true,pet));
    }
    for (auto text : {"1:6554x","1:-1","1:4294967296","2:6554","1:74491","1:"})
        assert(!Area52Build::ReadFeaturedCombatPet(std::string("###AREA52_FEATURED_COMBAT_PET\n")+text,0,true,pet));
    assert(Area52Build::FeaturedHunterPet(6554,139)==9906554);
}
