#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <vector>
using uint32=std::uint32_t;
namespace AscensionMysticEnchant{
using Slots=std::array<uint32,17>;
@TYPES@
struct State{bool Loaded=true,DraftResolved=true;std::set<uint32>Known,Applied,DraftEntitlement;};
struct Aura{unsigned stacks=0;void SetStackAmount(unsigned value){stacks=value;}};
struct Custom{void*value=nullptr;template<class T>T*Get(char const*){return static_cast<T*>(value);}};
struct Player{bool realm=true,alive=true,inWorld=true;unsigned guid=7,level=80,adds=0,removes=0,saves=0;Slots slots{};Custom CustomData;std::set<unsigned>denied;std::map<std::pair<unsigned,unsigned>,Aura>auras;bool IsInWorld()const{return inWorld;}bool IsAlive()const{return alive;}unsigned GetLevel()const{return level;}unsigned GetGUID()const{return guid;}struct SettingValue{unsigned value=0;};SettingValue GetPlayerSetting(char const*,unsigned)const{return {};}void UpdatePlayerSetting(std::string const&,unsigned i,unsigned v){slots[i]=v;}void SaveToDB(bool,bool){++saves;}void RemoveAurasDueToSpell(unsigned id,unsigned source){removes+=auras.erase({id,source});}Aura*GetAura(unsigned id,unsigned source){auto i=auras.find({id,source});return i==auras.end()?nullptr:&i->second;}Aura*AddAura(unsigned id,Player*p){assert(p==this);++adds;return &auras[{id,guid}];}};
Catalog Data;std::map<uint32,uint32>Connected;constexpr char StateKey[]="fixture";
bool Applies(Player*p){return p&&p->realm;}Slots ReadSlots(Player*p){return p->slots;}std::string Setting(Player*){return "slots";}void SendSlots(Player*){}bool InvestmentMet(Player*p,Entry const&e,bool){return !p->denied.contains(e.Spell);}
@CAPACITY@
@ARRANGE@
@VALIDATE@
@OWNED@
@SYNC@
}
int main(){using namespace AscensionMysticEnchant;State state;Player p;p.CustomData.value=&state;state.Known={103030,81111,81091,933589};Connected={{103030,3},{81111,1},{81091,1},{933589,3}};for(unsigned id:state.Known){auto&e=Data.BySpell[id];e.Spell=id;e.Level=1;e.Quality=(id==81111||id==81091)?4:3;}
p.slots[2]=81111;p.slots[4]=p.slots[5]=p.slots[6]=103030;p.slots[7]=933589;p.auras[{999,7}]={9};p.auras[{103030,88}]={2};auto originalSlots=p.slots;auto originalKnown=state.Known;
Synchronize(&p);assert(p.GetAura(103030,7)->stacks==3&&p.GetAura(81111,7)&&p.GetAura(933589,7));unsigned adds=p.adds;Synchronize(&p);assert(p.adds==adds&&p.slots==originalSlots&&state.Known==originalKnown);
p.slots[1]=81091;auto withConflict=p.slots;Synchronize(&p);assert(!p.GetAura(103030,7)&&!p.GetAura(81111,7)&&p.GetAura(81091,7)&&p.GetAura(933589,7));assert(p.GetAura(103030,88)&&p.GetAura(999,7)&&p.slots==withConflict&&state.Known==originalKnown);adds=p.adds;Synchronize(&p);assert(p.adds==adds);
p.slots[1]=0;Synchronize(&p);assert(p.GetAura(103030,7)->stacks==3&&p.GetAura(81111,7)&&!p.GetAura(81091,7));p.slots[6]=0;Synchronize(&p);assert(p.GetAura(103030,7)->stacks==2);p.denied.insert(103030);Synchronize(&p);assert(!p.GetAura(103030,7)&&p.GetAura(81111,7));p.denied.clear();Synchronize(&p);assert(p.GetAura(103030,7)->stacks==2);
p.alive=false;Synchronize(&p);assert(!p.GetAura(103030,7)&&!p.GetAura(81111,7)&&p.GetAura(999,7)&&p.GetAura(103030,88));p.alive=true;Synchronize(&p);assert(p.GetAura(103030,7));state.Loaded=false;p.slots[1]=81091;Synchronize(&p);assert(p.GetAura(103030,7));state.Loaded=true;Synchronize(&p);assert(!p.GetAura(103030,7));p.slots[1]=0;state.Known.erase(81111);Synchronize(&p);assert(!p.GetAura(103030,7)&&!p.GetAura(81111,7));state.Known=originalKnown;Synchronize(&p);assert(p.GetAura(103030,7));assert(state.Known==originalKnown);
for(unsigned copies=0;copies<=3;++copies){p.slots={};for(unsigned i=0;i<copies;++i)p.slots[4+i]=103030;Synchronize(&p);assert(bool(p.GetAura(103030,7))==bool(copies));if(copies)assert(p.GetAura(103030,7)->stacks==copies);p.slots[1]=81091;Synchronize(&p);assert(!p.GetAura(103030,7));}
}
