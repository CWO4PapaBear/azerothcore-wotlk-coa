#include <algorithm>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <utility>
using uint32=std::uint32_t;using int32=std::int32_t;
struct SpellInfo{unsigned Id;SpellInfo const*GetFirstRankSpell()const{static SpellInfo root{527};return Id==988?&root:this;}};
struct Player;namespace AscensionFreePick{bool Applies(Player const*);}
struct Player{bool area=true,spirit=false,packet=false,clear=false;bool HasSpell(unsigned id)const{assert(id==84867);return spirit;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}std::pair<int,int>Cooldown(SpellInfo const*spellInfo,int rec,int catrec,bool spell=true,unsigned itemId=0,bool infinityCooldown=false){bool clearSpiritCooldown=false,needsCooldownPacket=false;@NATIVE@ packet=needsCooldownPacket;clear=clearSpiritCooldown;return{rec,catrec};}};
namespace AscensionFreePick{bool Applies(Player const*p){return p->area;}}
void Run(unsigned id,int rec,int category){SpellInfo info{id};for(bool area:{false,true})for(bool spirit:{false,true})for(bool spell:{false,true})for(bool item:{false,true})for(bool infinity:{false,true}){Player player;player.area=area;player.spirit=spirit;auto result=player.Cooldown(&info,rec,category,spell,item?1:0,infinity);bool reduced=id!=172&&area&&spirit&&spell&&!item&&!infinity;assert(result.first==(reduced?std::max(0,rec-3000):rec)&&result.second==(reduced?std::max(0,category-3000):category)&&player.packet==reduced&&!player.clear);}}
int main(){@CASES@ SpellInfo info{4987};Player player;player.spirit=true;for(int rec:{0,1,2999,3000,6000})for(int category:{0,1,2999,3000,6000}){auto result=player.Cooldown(&info,rec,category);assert(result.first==std::max(0,rec-3000)&&result.second==std::max(0,category-3000));}player.spirit=false;auto result=player.Cooldown(&info,6000,0);assert(result.first==6000&&!player.packet);}
