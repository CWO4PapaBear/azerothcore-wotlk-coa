
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint16=uint16_t;using uint32=uint32_t;
constexpr int CHEAT_COOLDOWN=1,SPELL_COOLDOWN_FLAG_NONE=0;
using PacketCooldowns=std::map<uint32,uint32>;
struct WorldPacket{PacketCooldowns rows;};
void BuildCooldownPacket(WorldPacket&p,int,PacketCooldowns const&v){p.rows=v;}
struct SpellInfo{uint32 Id,category;uint32 GetCategory()const{return category;}};
struct Spell{bool triggered=false;bool IsTriggered()const{return triggered;}};
struct Manager{std::map<uint32,SpellInfo> rows;std::map<uint32,uint32> roots;SpellInfo const*GetSpellInfo(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return roots.contains(id)?roots[id]:id;}}manager;
Manager*sSpellMgr=&manager;
uint32 clockNow=100000;
namespace GameTime{struct Time{uint32 count()const{return clockNow;}};Time GetGameTimeMS(){return {};}}
struct Cooldown{uint32 end;};
struct Player{bool area=true,cheat=false;std::map<uint32,int>known;std::set<uint32>inactive;std::map<uint32,std::vector<uint32>>origins;std::map<uint32,Cooldown>cd;std::vector<PacketCooldowns>packets;
bool GetCommandStatus(int)const{return cheat;}bool HasActiveSpell(uint32 id)const{return known.contains(id)&&!inactive.contains(id);}auto const&GetSpellMap()const{return known;}auto const&GetSpellCooldownMap()const{return cd;}std::vector<uint32>GetSpellInteractionOrigins(uint32 id)const{auto i=origins.find(id);return i==origins.end()?std::vector<uint32>{}:i->second;}
void BuildCooldownPacket(WorldPacket&p,int f,PacketCooldowns const&v){::BuildCooldownPacket(p,f,v);}void _AddSpellCooldown(uint32 id,uint16 cat,uint32 item,uint32 ms,bool a,bool b){assert(cat==1158&&!item&&a&&b);cd[id]={clockNow+ms};}void SendDirectMessage(WorldPacket*p){packets.push_back(p->rows);}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
namespace Area52GapCloserCooldowns{bool Apply(Player*,SpellInfo const*,std::uint32_t,Spell const*,bool);}
@SOURCE@
int main(){
for(uint32 id:{100,6178,11578,3411,20252,16979,49376,36554,999})manager.rows[id]={id,1158};
for(uint32 id:{6178,11578})manager.roots[id]=100;
for(uint32 id:{324,86358,900001,900002})manager.rows[id]={id,0};
Spell cast;auto apply=[&](Player&p,uint32 id){return Area52GapCloserCooldowns::Apply(&p,manager.GetSpellInfo(id),0,&cast,false);};
auto base=[](){Player p;for(uint32 id:{6178,11578,3411,20252,16979,49376,36554,324,86358})p.known[id]=1;return p;};
for(uint32 rank:{6178,11578}){auto p=base();assert(apply(p,rank));assert(!p.cd.contains(6178)&&!p.cd.contains(11578));for(uint32 id:{3411,20252,16979,49376,36554})assert(p.cd.at(id).end==108000);assert(p.cd.size()==5&&p.packets.size()==1&&p.packets[0].size()==5);assert(apply(p,rank)&&p.packets.size()==1);}
{auto p=base();p.known[100]=1;assert(apply(p,100));assert(!p.cd.contains(100)&&!p.cd.contains(6178));}
{auto p=base();p.cd[3411]={120000};p.cd[20252]={103000};p.inactive.insert(16979);assert(apply(p,6178));assert(p.cd[3411].end==120000&&p.cd[20252].end==108000&&!p.cd.contains(16979)&&!p.cd.contains(999));clockNow+=1000;assert(apply(p,6178));assert(p.cd[3411].end==120000&&p.cd[20252].end==109000);clockNow=100000;}
{auto p=base();p.known[900001]=1;p.known[900002]=1;p.origins[900001]={100};p.origins[900002]={16979};assert(apply(p,900001));assert(!p.cd.contains(6178)&&!p.cd.contains(900001)&&p.cd[900002].end==108000);}
{auto p=base();assert(apply(p,3411));assert(p.cd[6178].end==108000&&p.cd[11578].end==108000&&!p.cd.contains(3411));}
for(int mode=0;mode<8;++mode){auto p=base();Spell s;auto info=manager.GetSpellInfo(6178);uint32 item=0;bool infinite=false;Spell const*sp=&s;if(mode==0)p.area=false;if(mode==1)p.cheat=true;if(mode==2)s.triggered=true;if(mode==3)item=1;if(mode==4)infinite=true;if(mode==5)info=nullptr;if(mode==6)sp=nullptr;if(mode==7)p.inactive.insert(6178);assert(!Area52GapCloserCooldowns::Apply(&p,info,item,sp,infinite)&&p.cd.empty()&&p.packets.empty());}
{auto p=base();assert(!apply(p,324)&&!apply(p,86358)&&!apply(p,999));assert(p.cd.empty());}
}
