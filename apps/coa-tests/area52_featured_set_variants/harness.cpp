#include "Area52CreationPreview.h"
#include "Area52FeaturedCatalogEvents.h"
#include <cassert>
#include <iostream>
#include <set>
#include <string>

std::string Row(unsigned race, unsigned gender, unsigned hidden, unsigned item)
{
    std::string row = std::to_string(race) + "," + std::to_string(gender) + "," + std::to_string(hidden);
    for (unsigned i = 0; i < 12; ++i)
        row += "," + std::to_string(item + i);
    return row;
}

int main()
{
    using namespace Area52Build;
    std::vector<FeaturedSetVariant> variants;
    std::string const marker(FeaturedSetsMarker);
    FeaturedRewardItems items{};
    bool hidden = false;
    std::set<unsigned> archetypes;
    unsigned hiddenCount = 0;
    for (auto const& baseline : FeaturedSetDefaults)
    {
        archetypes.insert(baseline.Archetype);
        assert(ResolveFeaturedSet("", baseline.Archetype, baseline.Race, baseline.Gender, items, hidden));
        assert(std::equal(baseline.Items.begin(), baseline.Items.end(), items.begin()));
        assert(hidden == baseline.HideHelmet);
        hiddenCount += hidden;
        if (hidden)
            assert(items[0]);
    }
    assert(archetypes.size() == 56 && hiddenCount == 5);
    std::string description = marker + "1;" + Row(1, 0, 2, 400) + ";" + Row(0, 2, 1, 100)
        + ";" + Row(0, 0, 0, 200) + ";" + Row(1, 2, 1, 300);
    assert(ResolveFeaturedSet(description, 1, 1, 0, items, hidden) && items[0] == 400 && hidden);
    assert(ResolveFeaturedSet(description, 1, 2, 0, items, hidden) && items[0] == 200 && !hidden);
    assert(ResolveFeaturedSet(description, 1, 1, 1, items, hidden) && items[0] == 300 && hidden);
    assert(ResolveFeaturedSet(description, 1, 2, 1, items, hidden) && items[0] == 100 && hidden);
    std::string const legacy = "###AREA52_FEATURED_VANITY\n1:1,2,3,4,5,6,7,8,9,10,11,12,13,14";
    assert(ResolveFeaturedSet(legacy + "\n" + description, 1, 1, 0, items, hidden));
    assert(items[12] == 13 && items[13] == 14);
    assert(ResolveFeaturedSet(legacy, 1, 1, 0, items, hidden) && items[0] == 1);
    for (auto const& baseline : FeaturedSetDefaults)
        if (baseline.Items[9] == 931452 || baseline.Items[9] == 175249)
        {
            assert(ResolveFeaturedSet(legacy, baseline.Archetype, baseline.Race, baseline.Gender, items, hidden));
            assert(items[9] == baseline.Items[9] && items[10] == baseline.Items[10]);
            assert(items[10] == 931455 || items[10] == 183606);
        }
    for (auto const& bad : {"2;", "1;", "1;;", "1;-1,0,0", "1;9,0,0", "1;0,3,0", "1;0,0,3",
        "1;0,0,0,4294967296", "1;0,0,0,1"})
        assert(!ReadFeaturedSetVariants(marker + bad, variants));
    assert(!ReadFeaturedSetVariants("x" + description, variants));
    assert(!ReadFeaturedSetVariants(description + "\n" + description, variants));
    assert(!ReadFeaturedSetVariants(marker + "1;" + Row(0, 2, 0, 1) + ";" + Row(0, 2, 1, 2), variants));
    assert(!ReadFeaturedSetVariants("###AREA52_FEATURED_SETS", variants));
    assert(ReadFeaturedSetVariants(marker + "1", variants) && variants.empty());
    assert(!ReadFeaturedSetVariants(description + "\n###AREA52_FEATURED_SETSbroken", variants));
    assert(!ReadFeaturedSetVariants("###AREA52_FEATURED_SETSbroken\n" + description, variants));
    assert(ResolveFeaturedSet(marker + "1;0,2,0,0,0,0,0,0,0,0,0,0,0,0,0",
        1, 1, 0, items, hidden) && items[0] == 0 && items[9] == 0);
    std::string all = marker + "1";
    for (unsigned race : {0u, 1u, 2u, 3u, 4u, 5u, 6u, 7u, 8u, 10u, 11u})
        for (unsigned gender = 0; gender < 3; ++gender)
            all += ";" + Row(race, gender, 2, 1);
    assert(ReadFeaturedSetVariants(all, variants) && variants.size() == 33);
    assert(!ReadFeaturedSetVariants(all + ";" + Row(0, 2, 2, 1), variants));
    assert(CatalogSelectionChanged(description, marker + "1;" + Row(1, 0, 0, 401)));
    std::cout << "PASS 56 archetypes, 1120 defaults, hidden helmets, Hoplite shield, priority and strict metadata\n";
}
