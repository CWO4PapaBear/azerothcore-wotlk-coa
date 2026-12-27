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
int main(int argc, char**)
{
    Catalog catalog;
    assert(LoadCatalog(catalog));
    std::vector<std::pair<uint32_t, uint32_t>> selections = {SELECTIONS};
    Area52Build::Entry plan;
    plan.PrimaryStat = 0;
    for (auto [spell, level] : selections)
        plan.Spells.push_back({spell, level, {}, 0, {}});
    unsigned passed = 0, failed = 0; std::ofstream receipt(std::getenv("AREA52_PLAN_RESULT"));receipt<<"[";
    for (unsigned level = 1; level <= 80; ++level)
    {
        std::map<uint32_t, uint32_t> chosen;
        for (auto [spell, assignedLevel] : selections)
        {
            if (assignedLevel > level)
                continue;
            unsigned matches = 0;
            for (auto const& [id, entry] : catalog.Entries)
            {
                auto rank = std::find(entry.Spells.begin(), entry.Spells.end(), spell);
                if (rank == entry.Spells.end())
                    continue;
                chosen[id] = std::max(chosen[id], uint32_t(rank - entry.Spells.begin() + 1));
                ++matches;
            }
            assert(matches == 1);
        }
        std::vector<KnownEntry> picks;
        for (auto [id, rank] : chosen)
            picks.push_back({id, rank});
        std::vector<KnownEntry> output;
        auto result = Area52Build::Select(catalog, plan, level, output);
        unsigned ae = 0, te = 0;
        for (auto pick : IncludeMemberMasteries(catalog, picks))
        {
            ae += catalog.Entries.at(pick.EntryId).AE * pick.Rank;
            te += catalog.Entries.at(pick.EntryId).TE * pick.Rank;
        }
        auto budget = std::prev(catalog.Budgets.upper_bound(level))->second;
        if (!result)
        {
            std::cout << "FAIL level " << level << " reason " << result.Learn
                << " entry " << result.EntryId << " rank " << result.Rank
                << " AE " << ae << "/" << budget.AE << " TE " << te << "/" << budget.TE << '\n';
            ++failed;
        }
        else
        {
            ++passed;
            std::vector<KnownEntry> repeated;
            assert(Area52Build::Select(catalog, plan, level, repeated, output));
            assert(repeated.size()==output.size());
            for(unsigned i=0;i<output.size();++i)assert(output[i].EntryId==repeated[i].EntryId&&output[i].Rank==repeated[i].Rank);
        }
        receipt<<(level>1?",":"")<<"{\"level\":"<<level<<",\"passed\":"<<(result?"true":"false")<<",\"picks\":[";
        auto actual=IncludeMemberMasteries(catalog,output);
        for(unsigned i=0;i<actual.size();++i)receipt<<(i?",":"")<<"["<<actual[i].EntryId<<","<<actual[i].Rank<<"]";
        receipt<<"]}";

        auto included = IncludeMemberMasteries(catalog, picks);
        assert(IncludeMemberMasteries(catalog, included).size() == included.size());
    }
    receipt<<"]";receipt.close();

    for (unsigned masteryId : {1368u,1312u,1315u,1369u,1363u})
    {
        auto const& mastery = catalog.Entries.at(masteryId);
        assert((mastery.Flags & 0x1000) && mastery.AE == 1 && mastery.TE == 0);
        std::vector<KnownEntry> members;
        for (auto const& [id, entry] : catalog.Entries)
            if (std::find(entry.Masteries.begin(),entry.Masteries.end(),masteryId) != entry.Masteries.end())
            {
                assert(entry.AE == 1 && entry.TE == 0);
                members.push_back({id,1});
                auto included = IncludeMemberMasteries(catalog,{{id,1}});
                assert(std::count_if(included.begin(),included.end(),[&](auto const& x){return x.EntryId == masteryId;}) == 1);
                assert(IncludeMemberMasteries(catalog,included).size() == included.size());
            }
        assert(members.size() >= 3);
        Catalog gemProbe = catalog;
        gemProbe.Budgets[80] = {10000,10000};
        unsigned const member = members.front().EntryId;
        gemProbe.Entries.at(member).Quality = 4;
        gemProbe.Entries.at(member).QualityCost = 1000;
        assert(Validate(gemProbe,80,{{member,1}},{ }));
        gemProbe.Entries.at(member).Masteries.fill(0);
        auto denied = Validate(gemProbe,80,{{member,1},{masteryId,1}},{ });
        assert(!denied && denied.Learn == "CA_LEARN_TOO_MANY_LEGENDARY_ABILITIES");

        auto selected = IncludeMemberMasteries(catalog,members);
        assert(std::count_if(selected.begin(),selected.end(),[&](auto const& x){return x.EntryId == masteryId;}) == 1);
        selected.push_back({2870,1});
        std::vector<KnownEntry> remaining;
        assert(PlanMasteryRemoval(catalog,selected,masteryId,remaining));
        assert(remaining.size() == 1 && remaining[0].EntryId == 2870);
        assert(PlanMasteryRemoval(catalog,selected,members.front().EntryId,remaining));
        assert(remaining.size()+1 == selected.size());
        assert(std::any_of(remaining.begin(),remaining.end(),[&](auto const& x){return x.EntryId == masteryId;}));
    }
    assert(!Validate(catalog, 80, {{999999999, 1}}, {}));
    std::cout << "Native catalog progression: " << passed << " passed; " << failed << " failed\n";
    return failed ? 1 : 0;
}
