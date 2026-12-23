from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root/'src/server/game/Handlers/ItemHandler.cpp').read_text()
helpers = source[source.index('namespace\n{\nbool RecoverWalletVendor'):source.index('void WorldSession::HandleSellItemOpcode(')]
callers = source[source.index('void WorldSession::HandleSellItemOpcode('):source.index('void WorldSession::HandleBuyItemInSlotOpcode(')]
database = (root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
line = next(line for line in database.splitlines() if 'PrepareStatement(CHAR_INS_RECOVERY_ITEM,' in line)
assert 'CONNECTION_BOTH' in line
assert 'CharacterDatabase.Execute(stmt)' in callers
assert 'transaction->Append(statement)' in callers
prefix = r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <memory>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint64=std::uint64_t;
struct ObjectGuid{using LowType=unsigned;unsigned value=0;explicit operator bool()const{return value;}unsigned GetCounter()const{return value;}
 friend bool operator==(ObjectGuid a,ObjectGuid b){return a.value==b.value;}friend bool operator!=(ObjectGuid a,ObjectGuid b){return !(a==b);}
 static const ObjectGuid Empty;};const ObjectGuid ObjectGuid::Empty{};
#define LOG_DEBUG(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
constexpr unsigned MAX_MONEY_AMOUNT=2147483646;
enum {UNIT_NPC_FLAG_VENDOR,CREATURE_FLAG_EXTRA_NO_SELL_VENDOR,UNIT_STATE_DIED,SPELL_AURA_FEIGN_DEATH,
 SELL_ERR_CANT_FIND_VENDOR,SELL_ERR_CANT_SELL_TO_THIS_MERCHANT,SELL_ERR_CANT_SELL_ITEM,SELL_ERR_UNK,
 EQUIP_ERR_TOO_MUCH_GOLD,ITEM_FIELD_MAXDURABILITY,ITEM_FIELD_DURABILITY,ITEM_CHANGED,
 ACHIEVEMENT_CRITERIA_TYPE_MONEY_FROM_VENDORS,SELL_ERR_CANT_FIND_ITEM,BUY_ERR_NOT_ENOUGHT_MONEY,
 NULL_BAG,NULL_SLOT,EQUIP_ERR_OK,CONFIG_ITEMDELETE_VENDOR,CHAR_DEL_RECOVERY_ITEM,
 BUY_ERR_CANT_FIND_ITEM,PLAYER_FIELD_BUYBACK_PRICE_1=100,BUYBACK_SLOT_START=200};
struct ItemTemplate{unsigned SellPrice=5,ItemLevel=1,Quality=1,Class=1,SubClass=1;};
struct Player;struct Item{ObjectGuid guid{10};unsigned count=4,entry=4604,maxdur=0,dur=0;ItemTemplate proto;bool cloneFail=false;
 ObjectGuid GetOwnerGUID(){return {1};}ObjectGuid GetGUID(){return guid;}unsigned GetCount(){return count;}
 unsigned GetEntry(){return entry;}ItemTemplate const* GetTemplate(){return &proto;}bool IsNotEmptyBag(){return false;}
 bool IsRefundable(){return false;}unsigned GetUInt32Value(int f){return f==ITEM_FIELD_MAXDURABILITY?maxdur:dur;}
 Item* CloneItem(unsigned n,Player*){if(cloneFail)return nullptr;auto*p=new Item(*this);p->count=n;p->guid={11};return p;}
 void SetUInt32Value(int,unsigned v){dur=v;}void SetCount(unsigned v){count=v;}void SetState(int,Player*){}
 void SendUpdateToPlayer(Player*);void RemoveFromUpdateQueueOf(Player*){}unsigned GetBagSlot(){return 0;}unsigned GetSlot(){return 1;}};
struct Creature{bool HasFlagsExtra(int){return false;}} creature;
struct Statement{template<class T>void SetData(int,T){}};
struct Tx{bool valid=true;unsigned recovery=0;Player* player=nullptr;unsigned bag=0;uint64 gold=0;
 void Append(Statement*){++recovery;}void Invalidate(){valid=false;}bool IsValid(){return valid;}};
using CharacterDatabaseTransaction=std::shared_ptr<Tx>;
struct State{std::weak_ptr<Tx> TransactionRef;};
struct Future{bool value;bool get(){return value;}};struct Async{Future m_future;};
struct Database{bool fail=false;Statement stmt;CharacterDatabaseTransaction BeginTransaction(){return std::make_shared<Tx>();}
 Statement* GetPreparedStatement(int){return &stmt;}void Execute(Statement*){}Async AsyncCommitTransaction(CharacterDatabaseTransaction);} CharacterDatabase;
using CharacterDatabasePreparedStatement=Statement;using ItemPosCountVec=std::vector<unsigned>;using InventoryResult=int;
namespace WorldPackets::Item{struct SellItem{ObjectGuid ItemGuid{10},VendorGuid{2};unsigned Count=1;};struct BuybackItem{ObjectGuid VendorGuid{2};unsigned Slot=BUYBACK_SLOT_START;};}
struct WorldSession{Player*_player=nullptr;bool kicked=false;Player*GetPlayer(){return _player;}
 void KickPlayer(char const*){kicked=true;}void HandleSellItemOpcode(WorldPackets::Item::SellItem&);void HandleBuybackItem(WorldPackets::Item::BuybackItem&);};
struct Player{WorldSession session;Item item;Item* bag=&item;Item* buyback=nullptr;unsigned price=0,holds=0,updates=0,achievements=0,errors=0;
 bool recovery=false,failMoney=false,canStore=true,failStore=false,skipSave=false,hookZero=false,receipt=false;
 std::shared_ptr<State>state=std::make_shared<State>();uint64 gold=5000000000ULL,pending=5000000000ULL,dbGold=5000000000ULL;unsigned dbCount=4;
 Player(){session._player=this;}WorldSession*GetSession(){return &session;}auto GetAccountWalletState(){return state;}
 bool RequiresWalletRecovery(){return recovery;}void RequireWalletRecovery(){recovery=true;}
 Creature*GetNPCIfCanInteractWith(ObjectGuid,int){return &creature;}bool HasUnitState(int){return false;}void RemoveAurasByType(int){}
 Item*GetItemByGuid(ObjectGuid g){return bag&&bag->guid==g?bag:nullptr;}ObjectGuid GetGUID(){return {1};}ObjectGuid GetLootGUID(){return {};}
 void SendSellError(int,Creature*,ObjectGuid,int){++errors;}void SendEquipError(int,Item*,Item*){++errors;}
 void SendBuyError(int,Creature*,unsigned,int){++errors;}unsigned GetMoney(){return unsigned(std::min<uint64>(gold,MAX_MONEY_AMOUNT));}
 bool IsBeingTeleportedFar(){return false;}bool IsInWorld(){return true;}
 bool ModifyMoney(int32 delta){if(hookZero)delta=0;if(failMoney||(delta<0&&pending<uint64(-int64_t(delta))))return false;pending+=delta;return true;}
 void ItemRemovedQuestCheck(unsigned,unsigned){}void ItemAddedQuestCheck(unsigned,unsigned){}
 void AddItemToBuyBackSlot(Item*p,unsigned n,CharacterDatabaseTransaction t=nullptr){buyback=p;price=n;if(t)++t->recovery;}
 void RemoveItem(unsigned,unsigned,bool){bag=nullptr;}void UpdateTitansGrip(){}
 void UpdateAchievementCriteria(int,unsigned){++achievements;}
 bool HasEnoughMoney(unsigned n){return pending>=n;}Item*GetItemFromBuyBackSlot(unsigned){return buyback;}
 unsigned GetUInt32Value(unsigned){return price;}
 int CanStoreItem(int,int,ItemPosCountVec&,Item*,bool){return canStore?EQUIP_ERR_OK:999;}
 void RemoveItemFromBuyBackSlot(unsigned,bool){buyback=nullptr;}
 Item*StoreItem(ItemPosCountVec&,Item*p,bool){if(failStore)return nullptr;if(bag){bag->count+=p->count;return bag;}bag=p;return p;}
 void SaveToDB(CharacterDatabaseTransaction t,bool,bool){if(skipSave)return;if(holds||recovery){t->valid=false;return;}t->player=this;t->gold=pending;t->bag=bag?bag->count:0;if(receipt)state->TransactionRef=t;}
};
void Item::SendUpdateToPlayer(Player*p){++p->updates;}
Async Database::AsyncCommitTransaction(CharacterDatabaseTransaction t){bool ok=!fail&&t->valid;if(ok&&t->player){t->player->gold=t->gold;t->player->dbGold=t->gold;t->player->dbCount=t->bag;}return {{ok}};}
namespace Area52::Wallet{enum class QueueResult{Queued,Rejected};struct Mutation{unsigned c;uint64 d,v;};
 bool FlushPending(Player&p){return !p.recovery&&!p.holds;}bool HoldPending(Player&p){++p.holds;return true;}
 void ReleasePending(Player&p){if(p.holds)--p.holds;}bool AppendPending(Player&p,CharacterDatabaseTransaction t){return !p.holds&&t->valid;}
 bool ResolvePending(Player&,bool){return !CharacterDatabase.fail;}QueueResult QueueCurrencies(Player&p,std::vector<Mutation>const&){p.receipt=true;return QueueResult::Queued;}}
namespace LocalLevelScaling{ItemTemplate const*InstanceTemplateFor(Item*,ItemTemplate const*p){return p;}}
struct Scripts{
unsigned sales=0, buybacks=0;
void OnPlayerAfterSellItem(Player*,unsigned,unsigned,unsigned,unsigned,Creature*){++sales;}
void OnPlayerAfterBuyBackItem(Player*,unsigned,unsigned,unsigned,unsigned,Creature*){++buybacks;}
bool OnPlayerCanSellItem(Player*,Item*,Creature*){return true;}} scripts;auto*sScriptMgr=&scripts;
namespace AscensionItemRecovery{void(*Persist)(Player*)=nullptr;}
struct World{bool getBoolConfig(int){return true;}}world;auto*sWorld=&world;
struct DurabilityCostsEntry{unsigned multiplier[8]={1};};struct DurabilityQualityEntry{float quality_mod=1;};
template<class T>struct Store{T value;T*LookupEntry(unsigned){return &value;}};
Store<DurabilityCostsEntry>sDurabilityCostsStore;Store<DurabilityQualityEntry>sDurabilityQualityStore;
unsigned ItemSubClassToDurabilityMultiplierId(unsigned,unsigned){return 0;}
'''
tests = r'''
int main(){
 {Player p;WorldPackets::Item::SellItem sell;sell.Count=2;p.session.HandleSellItemOpcode(sell);
 assert(scripts.sales==1 && scripts.buybacks==0);
 assert(p.dbGold==5000000010ULL&&p.dbCount==2&&p.buyback&&p.buyback->count==2&&p.updates==2);
 WorldPackets::Item::BuybackItem buy;p.session.HandleBuybackItem(buy);
 assert(scripts.sales==1 && scripts.buybacks==1);
 assert(p.dbGold==5000000000ULL&&p.dbCount==4&&!p.buyback&&!p.recovery);}
 {Player p;p.failMoney=true;WorldPackets::Item::SellItem sell;p.session.HandleSellItemOpcode(sell);
 assert(p.item.count==4&&!p.buyback&&p.dbGold==5000000000ULL&&!p.updates&&!p.holds);}
 {Player p;p.item.cloneFail=true;WorldPackets::Item::SellItem sell;p.session.HandleSellItemOpcode(sell);
 assert(p.item.count==4&&!p.buyback&&p.pending==p.gold&&!p.holds);}
 {Player p;p.item.proto.SellPrice=MAX_MONEY_AMOUNT;WorldPackets::Item::SellItem sell;sell.Count=2;
 p.session.HandleSellItemOpcode(sell);assert(p.item.count==4&&!p.buyback&&!p.updates&&p.errors==1);}
 {Player p;p.item.maxdur=10;p.item.dur=8;WorldPackets::Item::SellItem sell;sell.Count=4;
 p.session.HandleSellItemOpcode(sell);assert(p.dbGold==5000000018ULL&&p.dbCount==0&&p.buyback->dur==8);}
 {Player p;CharacterDatabase.fail=true;WorldPackets::Item::SellItem sell;sell.Count=4;
 p.session.HandleSellItemOpcode(sell);assert(p.recovery&&p.session.kicked&&p.dbCount==4&&p.dbGold==5000000000ULL&&!p.updates&&!p.achievements);CharacterDatabase.fail=false;}
 {Player p;p.buyback=&p.item;p.bag=nullptr;p.price=10;p.failMoney=true;WorldPackets::Item::BuybackItem buy;
 p.session.HandleBuybackItem(buy);assert(p.buyback==&p.item&&!p.bag&&!p.updates&&!p.holds);}
 {Player p;p.buyback=&p.item;p.bag=nullptr;p.price=10;p.failStore=true;WorldPackets::Item::BuybackItem buy;
 p.session.HandleBuybackItem(buy);assert(p.recovery&&p.session.kicked&&!p.updates&&p.dbGold==5000000000ULL);}
 {Player p;p.buyback=&p.item;p.bag=nullptr;p.price=10;CharacterDatabase.fail=true;WorldPackets::Item::BuybackItem buy;
 p.session.HandleBuybackItem(buy);assert(p.recovery&&!p.updates&&p.dbGold==5000000000ULL);CharacterDatabase.fail=false;}
 {Player p;p.hookZero=true;WorldPackets::Item::SellItem sell;p.session.HandleSellItemOpcode(sell);
 assert(p.receipt&&p.dbGold==5000000000ULL&&p.dbCount==3&&!p.recovery);}
 {Player p;p.skipSave=true;WorldPackets::Item::SellItem sell;p.session.HandleSellItemOpcode(sell);
 assert(p.receipt&&p.recovery&&!p.updates&&p.dbGold==5000000000ULL&&p.dbCount==4);}
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp=Path(directory)
    (temp/'test.cpp').write_text(prefix+helpers+callers+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-fsanitize=undefined',str(temp/'test.cpp'),'-o',str(temp/'test')],check=True)
    subprocess.run([str(temp/'test')],check=True)
print('PASS 11 actual vendor caller adapter groups; native full handlers execute with fake inventory/database boundaries')
