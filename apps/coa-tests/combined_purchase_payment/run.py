from pathlib import Path
import subprocess,tempfile
import os,json
T=Path(os.environ['AREA52_COMBINED_FIXTURE'])
R=Path(__file__).resolve().parents[3]
header=(R/'src/server/coa/Area52VanityPurchase.h').read_text()
header='\n'.join(line for line in header.splitlines() if not line.startswith('#include'))
stub=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <future>
#include <memory>
#include <string>
#include <vector>
#include <map>
#include <fmt/format.h>
#include <fstream>
#include <iostream>
using uint8=uint8_t;using uint16=uint16_t;using uint32=uint32_t;
constexpr uint8 INVENTORY_SLOT_BAG_0=255,INVENTORY_SLOT_ITEM_START=23,INVENTORY_SLOT_ITEM_END=39;
constexpr uint8 INVENTORY_SLOT_BAG_START=19,INVENTORY_SLOT_BAG_END=23,NULL_BAG=0,NULL_SLOT=0;
constexpr uint8 EQUIPMENT_SLOT_START=0,KEYRING_SLOT_START=86,CURRENCYTOKEN_SLOT_END=118;
namespace Area52Master { std::map<uint32,int> Bundles; bool IsHeirloomCache(uint32){return false;} }
constexpr int EQUIP_ERR_OK=0;
struct Guid{uint32 n;uint32 GetCounter()const{return n;}};
struct Transaction{std::vector<std::string> statements;template<class...A>void Append(char const* f,A...a){statements.push_back(fmt::format(fmt::runtime(f),a...));}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Callback{std::future<bool> m_future;};
struct Database{
 int calls=0,fail=0;bool committed=false;std::vector<CharacterDatabaseTransaction> history;
 auto BeginTransaction(){return std::make_shared<Transaction>();}
 Callback AsyncCommitTransaction(CharacterDatabaseTransaction t){++calls;history.push_back(t);bool ok=calls!=fail;if(calls==2)committed=ok;std::promise<bool> p;p.set_value(ok);return {p.get_future()};}
} CharacterDatabase;
struct Player;
struct Item{uint32 entry=0,count=0,id=0;bool bound=false;static inline bool createFails=false;
 static Item* CreateItem(uint32 id,uint32 count,Player*){return createFails?nullptr:new Item{id,count,900};}
 uint32 GetEntry(){return entry;}uint32 GetCount(){return count;}Guid GetGUID(){return {id};}
 bool IsInTrade(){return false;}
 void SetBinding(bool b){bound=b;}
 void SaveToDB(CharacterDatabaseTransaction t){t->Append("INSERT INTO item_instance(guid,owner_guid,count,flags,enchantments) VALUES({},7,{},1,0x20)",id,count);}
};
struct Bag:Item{std::vector<Item*> items;uint32 GetBagSize(){return items.size();}Item* GetItemByPos(uint32 i){return items[i];}};
struct Pos{uint16 pos;uint32 count;};using ItemPosCountVec=std::vector<Pos>;
struct Session{uint32 GetAccountId(){return 9;}};
struct Player{std::map<uint16,Item*> items;Bag bag;Session session;bool full=false,notified=false;uint32 charged=0;Item* delivered=nullptr;
 Player(){bag.id=800;bag.entry=10;}
 bool HasItemCount(uint32 id,uint32 n){uint32 found=0;for(auto [p,i]:items)if(i->entry==id)found+=i->count;for(auto i:bag.items)if(i->entry==id)found+=i->count;return found>=n;}
 int CanStoreNewItem(uint8,uint8,ItemPosCountVec& d,uint32,uint32){if(full)return 1;d.push_back({uint16(0xff20),1});return 0;}
 Item* GetItemByPos(uint16 p){auto i=items.find(p);return i==items.end()?nullptr:i->second;}
 Item* GetItemByPos(uint8 bag,uint8 slot){return GetItemByPos(uint16(bag)*256+slot);}
 Bag* GetBagByPos(uint8 p){return p==19?&bag:nullptr;}
 Guid GetGUID(){return {7};}Session* GetSession(){return &session;}
 void SaveInventoryAndGoldToDB(CharacterDatabaseTransaction t){t->Append("SELECT 1");}
 void DestroyItemCount(Item* item,uint32& cost,bool){assert(CharacterDatabase.committed);assert(item->count>=cost);item->count-=cost;charged+=cost;cost=0;}
 Item* StoreItem(ItemPosCountVec const& d,Item* i,bool){assert(CharacterDatabase.committed);auto old=GetItemByPos(d[0].pos);if(old){++old->count;delete i;delivered=old;}else{items[d[0].pos]=i;delivered=i;}return delivered;}
 void SendNewItem(Item*,uint32,bool,bool){assert(CharacterDatabase.committed);notified=true;}
};
'''
tests=r'''
void reset(){CharacterDatabase=Database{};Item::createFails=false;}
void output(char const* name){std::ofstream f(std::string("/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/aura-discovery-20261201/cosmetic-effects-20261202/purchase-checks-payment-transactions/")+name+".sql");for(auto& s:CharacterDatabase.history.back()->statements)f<<s<<";\n";}
int main(){
 {reset();Player p;Item t{975001,3000,1};p.items[0xff17]=&t;assert(Area52Vanity::Purchase(&p,42,2000,false));assert(p.charged==2000&&!p.notified);assert(CharacterDatabase.calls==2);output("collectible");}
 {reset();Player p;Item t{975001,20,1},t2{975001,20,2};p.items[0xff17]=&t;p.bag.items={&t2};assert(Area52Vanity::Purchase(&p,42,30,false));assert(p.charged==30);output("split-token-stacks");}
 for(int fail:{1,2}){reset();CharacterDatabase.fail=fail;Player p;Item t{975001,100,1};p.items[0xff17]=&t;assert(!Area52Vanity::Purchase(&p,42,30,false));assert(!p.charged&&!p.notified);}
 for(uint32 cost:{0u,101u,5000001u}){reset();Player p;Item t{975001,100,1};p.items[0xff17]=&t;assert(!Area52Vanity::Purchase(&p,42,cost,false));assert(!CharacterDatabase.calls&&!p.charged);}
 {reset();Player p;Item t{975001,100,1};p.items[0xff17]=&t;p.full=true;assert(!Area52Vanity::Purchase(&p,42,30,true));assert(!CharacterDatabase.calls&&!p.charged);}
 {reset();Item::createFails=true;Player p;Item t{975001,100,1};p.items[0xff17]=&t;assert(!Area52Vanity::Purchase(&p,42,30,true));assert(!p.charged&&!CharacterDatabase.calls);}
 {reset();Player p;Item t{975001,100,1};p.items[0xff17]=&t;assert(Area52Vanity::Purchase(&p,42,30,true));assert(p.charged==30&&p.notified&&p.delivered->bound);output("consumable-new");delete p.delivered;}
 {reset();Player p;Item t{975001,100,1},old{42,3,5};p.items[0xff17]=&t;p.items[0xff20]=&old;assert(Area52Vanity::Purchase(&p,42,30,true));assert(old.count==4&&old.bound&&p.notified);output("consumable-stack");}
 {reset();CharacterDatabase.fail=2;Player p;Item t{975001,100,1},old{42,3,5};p.items[0xff17]=&t;p.items[0xff20]=&old;assert(!Area52Vanity::Purchase(&p,42,30,true));assert(old.count==3&&!old.bound&&!p.charged&&!p.notified);}
 std::cout<<"PASS native payment preparation/confirmed async commit ordering, bounds, bag capacity, allocation failure, split stacks and no online mutation on commit failure\n";
}
'''
(T/'purchase-checks-payment-transactions').mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    p=Path(d);tests=tests.replace('42', '1617000')
    (p/'test.cpp').write_text(stub+header+tests)
    subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-I'+str(R/'deps/fmt/include'),'-DFMT_HEADER_ONLY','-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
