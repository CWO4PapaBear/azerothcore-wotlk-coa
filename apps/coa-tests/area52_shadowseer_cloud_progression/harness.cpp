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
    Area52Build::Entry plan;
    plan.PrimaryStat = 3;
    std::vector<std::pair<uint32_t, uint32_t>> selections = {SELECTIONS};
    for (auto [spell, level] : selections)
        plan.Spells.push_back({spell, level, {}, 0, {}});
    unsigned failed = 0;
    std::ofstream receipt(std::getenv("AREA52_PLAN_RESULT"));
    receipt << "[";
    for (unsigned level = 1; level <= 80; ++level)
    {
        std::vector<KnownEntry> output;
        auto result = Area52Build::Select(catalog, plan, level, output);
        if (!result)
        {
            std::cout << "FAIL level " << level << " reason " << result.Learn
                << " entry " << result.EntryId << " rank " << result.Rank << '\n';
            ++failed;
        }
        else
        {
            std::vector<KnownEntry> repeat;
            assert(Area52Build::Select(catalog, plan, level, repeat, output));
            assert(repeat.size() == output.size());
            for (unsigned i = 0; i < repeat.size(); ++i)
                assert(repeat[i].EntryId == output[i].EntryId && repeat[i].Rank == output[i].Rank);
        }
        receipt << (level > 1 ? "," : "") << "{\"level\":" << level
            << ",\"passed\":" << (result ? "true" : "false") << "}";
    }
    receipt << "]"; receipt.flush(); std::cout.flush();
    assert(failed == 0);
    std::puts("PASS actual Featured Select/Validate and native catalog reader on all80 level prefixes, tier levels, AE/TE, group/mastery/quality/prerequisite checks and idempotent plan selection. No live player or gameplay execution.");
}
