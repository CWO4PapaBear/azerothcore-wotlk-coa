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
struct ClientDBC{std::vector<char> data;uint32_t count=0,size=0;struct Record{char const* row;char const* pool;uint32_t GetUInt32(uint32_t c)const{uint32_t v;std::memcpy(&v,row+c*4,4);return v;}uint8_t GetUInt8(uint32_t c)const{return uint8_t(row[c]);}char const* GetString(uint32_t c)const{return pool+GetUInt32(c);}};bool Load(std::string const& path,uint32_t){std::ifstream f(path,std::ios::binary);if(!f)return false;data={std::istreambuf_iterator<char>(f),{}};if(data.size()<20)return false;std::memcpy(&count,data.data()+4,4);std::memcpy(&size,data.data()+12,4);return data.size()>=20+count*size;}uint32_t GetRecordCount()const{return count;}uint32_t GetRecordSize()const{return size;}Record GetRecord(uint32_t i)const{return {data.data()+20+i*size,data.data()+20+count*size};}};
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
    if (argc > 1)
        for (auto& [spell, level] : selections)
        {
            if (spell == 6789 && level == 47)
                level = 48;
            else if (spell == 47201)
                level = 55;
            else if (spell == 47202)
                level = 56;
            else if (spell == 47203)
                level = 57;
        }
    Area52Build::Entry plan;
    plan.PrimaryStat = 1;
    for (auto [spell, level] : selections)
        plan.Spells.push_back({spell, level, {}, 0, {}});
    unsigned passed = 0, failed = 0;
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
            ++passed;
        auto included = IncludeMemberMasteries(catalog, picks);
        assert(IncludeMemberMasteries(catalog, included).size() == included.size());
    }
    assert(!Validate(catalog, 80, {{999999999, 1}}, {}));
    std::cout << "Native catalog progression: " << passed << " passed; " << failed << " failed\n";
    return failed ? 1 : 0;
}
