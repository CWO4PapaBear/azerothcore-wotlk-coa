#include <array>
#include <algorithm>
#include "Area52SupplementalSpellMods.h"
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;
constexpr int SPELLMOD_DAMAGE=0,SPELLMOD_CASTING_TIME=10,SPELLFAMILY_DRUID=7;
struct flag96 {std::array<uint32,3> x;flag96(uint32 a,uint32 b,uint32 c):x{a,b,c}{} bool operator==(flag96 const&)const=default;};
struct SpellInfo {uint32 Id=0,SpellFamilyName=0;bool allowed=true;bool IsAffectedBySpellMods()const{return allowed;}};
struct SpellModifier {uint32 spellId=0;int op=0;flag96 mask{0,0,0};};
struct Manager {std::map<uint32,SpellInfo> records;SpellInfo const* GetSpellInfo(uint32 id){auto i=records.find(id);return i==records.end()?nullptr:&i->second;}} manager;
Manager* sSpellMgr=&manager;
struct Player;
namespace AscensionFreePick {bool Applies(Player const*);}
struct Player {
 bool area=true;std::map<uint32,uint32> roots;
 bool MatchesSpellInteraction(uint32 id,uint32 root)const{auto i=roots.find(id);return id==root||(i!=roots.end()&&i->second==root);}
 bool server(SpellModifier* mod,SpellInfo* spellInfo){SERVER_BRANCH
 return false;}
 flag96 mask(SpellModifier* candidate,uint32 family,bool useAscensionSpellModifierLayout=true){CLIENT_MASK
 return clientMask(candidate,family);}
 std::vector<uint32> families(SpellModifier* mod,uint32 spellFamily,bool useAscensionSpellModifierLayout=true){FAMILIES
 return families;}
};
namespace AscensionFreePick {bool Applies(Player const* p){return p->area;}}
int main(){
 Player p;SpellModifier mod{965365,0,{538968064,32768,0}};manager.records[965365]={965365,3,true};
 for(uint32 id:{2912u,8949u,8950u,8951u,9875u,9876u,25298u,26986u,48464u,48465u,999000u}){
  p.roots[id]=2912;SpellInfo spell{id,7,true};assert(p.server(&mod,&spell));
  spell.allowed=false;assert(!p.server(&mod,&spell));spell.allowed=true;
  p.area=false;assert(!p.server(&mod,&spell));p.area=true;
  mod.op=10;assert(!p.server(&mod,&spell));mod.op=0;
 }
 SpellInfo wrong{8921,7,true};assert(!p.server(&mod,&wrong));wrong={30451,3,true};assert(!p.server(&mod,&wrong));
 assert(p.mask(&mod,3)==mod.mask);assert(p.mask(&mod,7)==flag96(4,0,0));assert(p.mask(&mod,6)==flag96(0,0,0));
 assert(p.families(&mod,3)==std::vector<uint32>({3,7}));assert(p.families(&mod,7)==std::vector<uint32>({7}));
 p.area=false;assert(p.mask(&mod,7)==flag96(0,0,0));assert(p.families(&mod,3)==std::vector<uint32>({3}));p.area=true;
 assert(p.families(&mod,3,false)==std::vector<uint32>({3}));
 mod.op=10;assert(p.mask(&mod,7)==flag96(0,0,0));assert(p.families(&mod,3)==std::vector<uint32>({3}));mod.op=0;
 mod.spellId=944404;assert(!p.server(&mod,&wrong));
}
