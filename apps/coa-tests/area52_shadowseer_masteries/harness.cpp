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

int main(){Catalog c;assert(LoadCatalog(c));
for(unsigned mastery:{1321u,1364u}){std::vector<KnownEntry>members;for(auto const&[id,e]:c.Entries)if(e.Masteries[0]==mastery)members.push_back({id,1});assert(members.size()>=3);
for(auto member:members){auto selected=IncludeMemberMasteries(c,{member});assert(selected.size()==2&&selected[1].EntryId==mastery);assert(c.Entries.at(member.EntryId).AE==1);auto valid=Validate(c,80,{member},{});if(!valid)std::cerr<<"Invalid "<<mastery<<" member "<<member.EntryId<<" code "<<valid.Learn<<"\n";assert(valid);assert(IncludeMemberMasteries(c,selected).size()==2);
std::vector<KnownEntry>wanted;assert(PlanMasteryRemoval(c,selected,member.EntryId,wanted));assert(wanted.size()==1&&wanted[0].EntryId==mastery);assert(PlanMasteryRemoval(c,selected,mastery,wanted)&&wanted.empty());}
auto altered=c;for(auto member:members)altered.Entries.at(member.EntryId).QualityCost=100;assert(Validate(altered,80,members,{}));altered.Entries.at(mastery).QualityCost=100;assert(!Validate(altered,80,members,{}));
std::cout<<"PASS mastery "<<mastery<<" actual native catalog "<<members.size()<<" members autoaddition/1AE/qualityexemption/removal/idempotence\n";
}}
