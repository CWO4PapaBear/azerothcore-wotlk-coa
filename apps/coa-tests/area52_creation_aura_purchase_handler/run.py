from pathlib import Path
import os,json,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['AREA52_AURA_FIXTURE'])
def method(s,sig):
 start=s.index(sig);end=s.index('{',start)+1;depth=1
 while depth:depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end]
s=(R/'src/server/coa/Area52VanityBazaar.inc').read_text();compat=(R/'src/server/coa/AscensionCompat.cpp').read_text()
methods='\n'.join(method(s,sig) for sig in ('static bool IsConsumableVanityItem(', 'static bool Area52VanityItemOffered(', 'void PurchaseVanityItemWithBazaarTokens('))
methods+='\n'+method(compat,'[[nodiscard]] static bool IsVanityItemOffered(')+'\n'+method(compat,'[[nodiscard]] static bool IsVanityItemForPlayer(')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>
using uint8=uint8_t;using uint32=uint32_t;using uint64=uint64_t;
#define LOG_INFO(...)
constexpr uint32 VANITY_FLAG_NOT_OFFERED=8;
struct Session{};
struct Player{bool area=true;uint8 cls=10,race=1;Session s;Session* GetSession(){return &s;}uint8 getClass()const{return cls;}uint8 getRace()const{return race;}};
namespace AscensionFreePick{bool Applies(Player const* p){return p->area;}}
namespace Area52Master{std::map<uint32,int> Offers;}
namespace AscensionCollectibles{std::vector<uint32> SigilVanityItems;}
namespace Area52Vanity{constexpr uint32 Token=975001,MaximumPrice=5000000;bool succeeds=true;int calls=0;bool Purchase(Player*,uint32,uint32 cost,bool consumable){++calls;assert(cost==2000&&!consumable);return succeeds;}}
struct Field{uint32 value;template<class T>T Get(){return T(value);}};
struct Row{Field f;Field* Fetch(){return &f;}};
struct DB{uint32 price=2000;std::shared_ptr<Row> Query(char const*,uint32){return std::make_shared<Row>(Row{{price}});}}WorldDatabase;
struct Objects{std::set<uint32> ids;bool GetItemTemplate(uint32 id){return ids.contains(id);}}objects;
auto sObjectMgr=&objects;
enum class AscensionCompatConfig{UNLOCK_ALL_VANITY,REALM_TYPE};
struct Config{bool unlock=false;template<class T>T GetConfigValue(AscensionCompatConfig key){return key==AscensionCompatConfig::UNLOCK_ALL_VANITY?T(unlock):T(1);}}ascensionCompatConfig;
uint8 GetRealmTypeMask(){return 1;}
struct ChatHandler{ChatHandler(Session*){}void SendSysMessage(char const*){}};
struct VanityInfo{uint32 Flags=0,StoreRecord[77]{},CategoryMask=0;uint8 RealmTypeMask=1;uint32 RaceMask=0,ClassMask=0;};
struct State{uint32 AccountId=9;std::set<uint32> OwnedVanityItems;};
struct Service{std::map<uint32,VanityInfo> _vanityItems;std::shared_ptr<State> state=std::make_shared<State>();bool IsBankVanityItem(uint32){return false;}auto GetState(Player*){return state;}void CollectItem(Player*,State& owner,uint32 id,bool notify){assert(notify);owner.OwnedVanityItems.insert(id);}
METHODS
};
int main(){Player p;Service service;
IDS
for(uint32 id:ids){objects.ids.insert(id);service._vanityItems[id].StoreRecord[7]=1;auto before=Area52Vanity::calls;service.PurchaseVanityItemWithBazaarTokens(&p,id,2000);assert(service.state->OwnedVanityItems.contains(id)&&Area52Vanity::calls==before+1);service.PurchaseVanityItemWithBazaarTokens(&p,id,2000);assert(Area52Vanity::calls==before+1);service.state->OwnedVanityItems.erase(id);
service.PurchaseVanityItemWithBazaarTokens(&p,id,1999);assert(Area52Vanity::calls==before+1);Area52Vanity::succeeds=false;service.PurchaseVanityItemWithBazaarTokens(&p,id,2000);assert(!service.state->OwnedVanityItems.contains(id));Area52Vanity::succeeds=true;
service._vanityItems[id].Flags=8;before=Area52Vanity::calls;service.PurchaseVanityItemWithBazaarTokens(&p,id,2000);assert(Area52Vanity::calls==before);service._vanityItems[id].Flags=0;
p.area=false;service.PurchaseVanityItemWithBazaarTokens(&p,id,2000);assert(Area52Vanity::calls==before);p.area=true;}
}
'''.replace('METHODS',methods).replace('IDS','std::vector<uint32> ids{'+','.join(str(e['item']) for e in json.loads((T/'catalog.json').read_text())['auras'])+'};')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['g++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS current native Bazaar handler for forty new auras: purchase callback, ownership, duplicate/stale price/failure/other-realm rejection; native debit transaction is exercised separately')
