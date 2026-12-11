from pathlib import Path
import os, subprocess, tempfile, hashlib
root=Path(__file__).resolve().parents[3]
base=Path(os.environ.get('WALLET_MODULE_SOURCE',root))
exchange=base/'modules/mod-ethereal-bazaar/src/GrootCoinExchange.cpp'
text=exchange.read_text();start=text.index('        ExchangeResult Execute(')
end=text.index('\n    }\n\n    std::string_view Describe',start)
body=text[start:end]
adapter=r'''
#include <cassert>
#include <cstdint>
#include <memory>
#include <string>
#include <vector>
#include <utility>
using uint32=std::uint32_t; using uint64=std::uint64_t;
constexpr uint32 BAZAAR_TOKEN_ITEM=975001,COIN_ITEM=910001,NULL_BAG=0,NULL_SLOT=0,EQUIP_ERR_OK=0,CHAR_INS_GROOTCOIN_EXCHANGE=1;
#define LOG_INFO(...) ((void)0)
struct Item {};
using ItemPosCountVec=std::vector<int>;
enum class ExchangeResult {Ok,NotEnoughCoins,NoSpace,Failed};
struct Vendor { std::string source="test"; };
struct Statement { template<class T> void SetData(int,T const&) {} };
using CharacterDatabasePreparedStatement=Statement;
struct Transaction { bool valid=true,audit=false; void Append(Statement*) { audit=true; } };
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Future { bool value; bool get() { return value; } };
struct AsyncResult { Future m_future; };
struct Database {
 bool fail=false; int commits=0; Statement stmt; CharacterDatabaseTransaction last;
 CharacterDatabaseTransaction BeginTransaction() { return last=std::make_shared<Transaction>(); }
 Statement* GetPreparedStatement(int) { return &stmt; }
 void CommitTransaction(CharacterDatabaseTransaction const&) { ++commits; }
 AsyncResult AsyncCommitTransaction(CharacterDatabaseTransaction const& t) { ++commits; return {{!fail&&t->valid}}; }
} CharacterDatabase;
struct Session { uint32 GetAccountId() { return 7; } };
struct Guid { uint32 GetCounter() { return 1; } };
struct Player {
 bool shared=true,reject=false,flush=true,append=true,space=true,recovery=false;
 uint32 coins=5,persistedCoins=5,wallet=10,pending=0,physical=0,notices=0; Item item; Session session;
 uint32 CanStoreNewItem(uint32,uint32,ItemPosCountVec&,uint32,uint32) { return space?0:1; }
 Item* StoreNewItem(ItemPosCountVec const&,uint32,bool) { physical+=100; return &item; }
 void DestroyItemCount(Item*,uint32& n,bool) { coins-=n; n=0; }
 void SaveInventoryAndGoldToDB(CharacterDatabaseTransaction const&) {}
 Session* GetSession() { return &session; } Guid GetGUID() { return {}; }
 void SendNewItem(Item*,uint32,bool,bool) { ++notices; }
};
bool PlanCoins(Player* p,uint32 coins,std::vector<std::pair<Item*,uint32>>& debits) {
 if(p->coins<coins) return false; debits.push_back({&p->item,coins}); return true;
}
std::string NewOperationId() { return "test-operation"; }
namespace Area52::Wallet {
 enum class QueueResult { Queued,Rejected };
 bool UsesSharedCurrency(Player const& p,uint32) { return p.shared; }
 bool FlushPending(Player& p) { return p.flush; }
 QueueResult QueueCurrency(Player& p,uint32,uint64,uint64 amount) { if(p.reject) return QueueResult::Rejected; p.pending=amount; return QueueResult::Queued; }
 bool AppendPending(Player& p,CharacterDatabaseTransaction const& t) { if(!p.append) {t->valid=false;p.recovery=true;} return p.append; }
 bool ResolvePending(Player& p,bool) { if(CharacterDatabase.fail) {p.recovery=true;return false;} p.wallet+=p.pending;p.pending=0;p.persistedCoins=p.coins;return true; }
}
'''
tests=r'''
int main() {
 { Player p; assert(Execute(&p,{},1,100,100)==ExchangeResult::Ok); assert(p.wallet==110&&p.coins==4&&p.persistedCoins==4&&!p.physical&&!p.notices&&CharacterDatabase.last->audit); }
 { Player p; p.space=false; assert(Execute(&p,{},1,100,100)==ExchangeResult::Ok); assert(p.wallet==110&&!p.physical); }
 { Player p; p.reject=true; assert(Execute(&p,{},1,100,100)==ExchangeResult::Failed); assert(p.coins==5&&p.wallet==10&&!p.physical); }
 { Player p; p.flush=false; assert(Execute(&p,{},1,100,100)==ExchangeResult::Failed); assert(p.coins==5&&p.wallet==10); }
 { Player p; CharacterDatabase.fail=true; assert(Execute(&p,{},1,100,100)==ExchangeResult::Failed); assert(p.wallet==10&&p.persistedCoins==5&&p.recovery); CharacterDatabase.fail=false; }
 { Player p; p.append=false; assert(Execute(&p,{},1,100,100)==ExchangeResult::Failed); assert(p.wallet==10&&p.persistedCoins==5&&p.recovery); }
 { Player p; assert(Execute(&p,{},6,600,100)==ExchangeResult::NotEnoughCoins); assert(p.coins==5&&p.wallet==10); }
 { Player p; p.shared=false; assert(Execute(&p,{},1,100,100)==ExchangeResult::Ok); assert(p.wallet==10&&p.coins==4&&p.physical==100&&p.notices==1); }
 { Player p; p.shared=false;p.space=false;assert(Execute(&p,{},1,100,100)==ExchangeResult::NoSpace);assert(p.coins==5&&!p.physical); }
}
'''
with tempfile.TemporaryDirectory(prefix='wallet-module-exchange-') as d:
    p=Path(d);(p/'test.cpp').write_text(adapter+body+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-fsanitize=undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual exchange branch: wallet credit and coin/audit transaction, no room requirement, rejection/commit failure, unchanged legacy path.')
print('Exchange source',hashlib.sha256(exchange.read_bytes()).hexdigest())
print('Adapter boundary: DB and pending-wallet internals are fakes; persistence internals are covered by the wallet DB harnesses and native currency trading.')
