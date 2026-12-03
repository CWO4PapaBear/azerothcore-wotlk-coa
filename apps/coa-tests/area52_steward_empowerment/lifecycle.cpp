#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
using uint32=std::uint32_t;
using uint8=std::uint8_t;
struct State {bool Loaded=true,DraftResolved=true;std::set<uint32> Applied;};
constexpr char StateKey[]="test";
struct Aura{uint8 count=1;void SetStackAmount(uint8 c){count=c;}};
struct DataStore{State state;template<class T>T* Get(char const*){return &state;}};
struct SettingValue{uint32 value=0;};
struct Player{
 DataStore CustomData;bool inWorld=true,alive=true,area=true,owned=true,investment=true;std::array<uint32,5> slots{};std::map<uint32,Aura> auras;
 bool IsInWorld()const{return inWorld;}bool IsAlive()const{return alive;}uint32 GetLevel()const{return 80;}uint32 GetGUID()const{return 1;}
 SettingValue GetPlayerSetting(char const*,int)const{return {};}
 void UpdatePlayerSetting(uint32,uint32,uint32){}void SaveToDB(bool,bool){}
 void RemoveAurasDueToSpell(uint32 id,uint32){auras.erase(id);}Aura* GetAura(uint32 id,uint32){auto it=auras.find(id);return it==auras.end()?nullptr:&it->second;}
 Aura* AddAura(uint32 id,Player*){return &auras[id];}
};
struct Catalog{std::map<uint32,int> BySpell{{965365,0},{916821,0},{916896,0},{931122,0},{944404,0}};}Data;
bool Applies(Player* p){return p->area;}auto ReadSlots(Player* p){return p->slots;}
bool ArrangeSlots(Catalog const&,std::array<uint32,5>&){return true;}
bool ValidateOwnedSlots(State const&,std::array<uint32,5>const&,uint32){return true;}
bool InvestmentMet(Player* p,int,bool){return p->investment;}
uint32 Setting(Player*){return 0;}void SendSlots(Player*){}
namespace Area52Steward{void Synchronize(Player*){}}
SYNCHRONIZE
int main(){
 for(uint32 id:{965365u,916821u,916896u,931122u,944404u}){
  Player p;
  for(int n:{0,1,2,3,2,1,0,3,0}){
   p.slots.fill(0);for(int i=0;i<n;++i)p.slots[i]=id;Synchronize(&p);
   assert((p.auras.count(id)!=0)==(n!=0));if(n)assert(p.auras.at(id).count==n);
   Synchronize(&p);if(n)assert(p.auras.at(id).count==n);
  }
  p.slots={id,id,id,0,0};Synchronize(&p);p.investment=false;Synchronize(&p);assert(p.auras.empty());
  p.investment=true;Synchronize(&p);assert(p.auras.at(id).count==3);
  p.alive=false;Synchronize(&p);assert(p.auras.empty());p.alive=true;Synchronize(&p);assert(p.auras.at(id).count==3);
  p.area=false;Synchronize(&p);assert(p.auras.empty());p.area=true;
  p.CustomData.state.Loaded=false;Synchronize(&p);assert(p.auras.empty());p.CustomData.state.Loaded=true;
  p.inWorld=false;Synchronize(&p);assert(p.auras.empty());p.inWorld=true;Synchronize(&p);assert(p.auras.at(id).count==3);
  p.auras.erase(id);Synchronize(&p);assert(p.auras.at(id).count==3);
 }
}
