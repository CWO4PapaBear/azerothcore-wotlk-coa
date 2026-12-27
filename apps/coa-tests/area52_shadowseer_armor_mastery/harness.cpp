#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <span>
#include <string>
#include <string_view>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using uint64=std::uint64_t;using int32=std::int32_t;
#define ASSERT(value, ...) assert(value)
#define LOG_ERROR(...) ((void)0)
template<class T> void EndianConvert(T&) {static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__);}
NATIVE_READER
std::string GetClientDBCPath(char const* file){return std::string(std::getenv("AREA52_DBC_DIR"))+"/"+file;}
namespace AscensionFreePick
{
struct KnownEntry{uint32_t EntryId,Rank,ChosenRank=0;bool Extra=false;uint32_t Order=0;};
TYPES
constexpr std::array<uint32_t,4> QualityLimits={10,12,11,6};
FUNCTIONS
}
namespace Area52Build
{
PROTOCOL_FIELDS
SELECT_FUNCTION
}
using namespace AscensionFreePick;
int main()
{
    Catalog catalog;
    assert(LoadCatalog(catalog));
    uint32 mastery = 0;
    for (auto const& [id, entry] : catalog.Entries)
        if (std::find(entry.Spells.begin(), entry.Spells.end(), 92166) != entry.Spells.end())
        {
            assert(!mastery);
            mastery = id;
        }
    assert(mastery);
    for (uint32 member : {2713u, 2971u})
    {
        auto const& entry = catalog.Entries.at(member);
        assert(std::find(entry.Masteries.begin(), entry.Masteries.end(), mastery) != entry.Masteries.end());
        std::vector<KnownEntry> requested = {{member, 1}};
        auto selected = IncludeMemberMasteries(catalog, requested);
        assert(selected.size() == 2 && selected[1].EntryId == mastery);
        assert(Validate(catalog, 80, requested, {}));
        auto repeat = IncludeMemberMasteries(catalog, selected);
        assert(repeat.size() == selected.size());
        std::vector<KnownEntry> wanted;
        assert(PlanMasteryRemoval(catalog, selected, member, wanted));
        assert(wanted.size() == 1 && wanted[0].EntryId == mastery);
        assert(PlanMasteryRemoval(catalog, selected, mastery, wanted) && wanted.empty());
    }
    std::vector<KnownEntry> both = {{2713, 1}, {2971, 1}};
    auto selected = IncludeMemberMasteries(catalog, both);
    assert(selected.size() == 3 && selected.back().EntryId == mastery);
    assert(Validate(catalog, 80, both, {}));
    std::vector<KnownEntry> wanted;
    assert(PlanMasteryRemoval(catalog, selected, 2713, wanted));
    assert(wanted.size() == 2);
    assert(PlanMasteryRemoval(catalog, selected, mastery, wanted) && wanted.empty());
    assert(!PlanMasteryRemoval(catalog, {}, mastery, wanted));
    std::cout << "PASS actual frozen CharacterAdvancement native catalog -> armor mastery " << mastery
        << " spell92166: either/both selected armor, automatic once, validate/budget, repeat, member removal retains paid mastery, mastery removal clears dependents; Player selected-spell learning/restoration tested separately.\n";
}
