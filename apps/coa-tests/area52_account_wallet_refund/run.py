from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/Area52WalletRefund.cpp').read_text()
s='\n'.join(line for line in s.splitlines() if not line.startswith('#include'))
stub=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
#include <limits>
#include <memory>
#include <string>
#include "Area52WalletOperation.h"
#include "Area52WalletBoundReserve.h"
constexpr unsigned MAX_ITEM_EXTENDED_COST_REQUIREMENTS=5,SMSG_ITEM_REFUND_RESULT=1,NULL_BAG=0,NULL_SLOT=0,EQUIP_ERR_OK=0;
using ItemPosCountVec=std::vector<unsigned>;
enum {CHAR_SEL_A52_BOUND_REFUND,CHAR_INS_A52_BOUND_REFUND_REDEMPTION,CHAR_DEL_A52_BOUND_REFUND};
struct Statement {int id;std::map<int,std::uint64_t> values;template<class T>void SetData(int i,T v){if constexpr(std::is_integral_v<T>)values[i]=v;}};
struct Transaction {std::vector<std::unique_ptr<Statement>> statements;void Append(Statement* s){statements.emplace_back(s);}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Guid {std::uint64_t value=7;auto GetCounter(){return value;}operator std::uint64_t()const{return value;}};
struct WorldPacket {std::vector<std::uint64_t> values;WorldPacket(unsigned,unsigned){} template<class T>auto& operator<<(T v){values.push_back(v);return *this;}};
struct Session {bool bot=false,kicked=false;bool IsBot(){return bot;}unsigned GetAccountId(){return 1;}void KickPlayer(char const*){kicked=true;}};
struct Item {Guid guid;unsigned money=10;bool refundable=true;auto GetGUID(){return guid;}unsigned GetPaidMoney(){return money;}unsigned GetBagSlot(){return 0;}unsigned GetSlot(){return 1;}void SetNotRefundable(void*,bool,CharacterDatabaseTransaction*){refundable=false;}};
struct ItemExtendedCostEntry {unsigned reqhonorpoints=5,reqarenapoints=3,reqitem[5]{975001,383080,2447,0,0},reqitemcount[5]{20,2,2,0,0};};
inline bool committed=false,appendOK=true,storeOK=true;
struct Player {Session session;bool area52=true,recovery=false,removed=false,room=true,snapshot=true;unsigned success=0,errors=0,notices=0;Item reward;
 Session* GetSession(){return &session;}bool RequiresWalletRecovery(){return recovery;}void RequireWalletRecovery(){recovery=true;}
 unsigned CanStoreNewItem(unsigned,unsigned,ItemPosCountVec&,unsigned,unsigned){return room?0:1;}
 void DestroyItem(unsigned,unsigned,bool){removed=true;}Item* StoreNewItem(ItemPosCountVec&,unsigned,bool,unsigned,bool){return storeOK?&reward:nullptr;}
 bool AppendInventoryAndGoldSnapshot(CharacterDatabaseTransaction){return snapshot;}
 void SendDirectMessage(WorldPacket* p){if(p->values.at(1)==0){assert(committed);++success;}else ++errors;}
 void SendNewItem(Item*,unsigned,bool,bool,bool){assert(committed);++notices;}};
namespace AscensionFreePick {bool Applies(Player* p){return p->area52;}}
struct Realm {struct {unsigned Realm=52;}Id;}realm;
struct Scripts {int adjustment=0;unsigned calls=0;void OnPlayerMoneyChanged(Player*,std::int32_t& value){value+=adjustment;++calls;}}scripts;
auto* sScriptMgr=&scripts;
struct Field {std::uint64_t value=7;template<class T>T Get(){return T(value);}};
struct Row {Field field;Field* Fetch(){return &field;}};
struct Database {Row row;bool readable=true;CharacterDatabaseTransaction last;
 auto BeginTransaction(){last=std::make_shared<Transaction>();return last;}
 Statement* GetPreparedStatement(int id){return new Statement{id,{}};}
 Row* Query(Statement* statement){assert(statement->id==CHAR_SEL_A52_BOUND_REFUND);delete statement;return readable?&row:nullptr;}}CharacterDatabase;
namespace Area52::Wallet {
 enum class CheckoutResult {Legacy,Ready,Rejected,Unavailable};
 enum class SettlementResult {Committed,Rejected,Unresolved};
 struct Checkout {unsigned Realm=52,Account=1;std::string Operation=std::string(32,'a');OperationPlan Plan;ReserveRequest Reserve;};
 std::map<std::uint32_t, Balance> balances;bool migrated=true,available=true;unsigned notified=0;SettlementResult outcome=SettlementResult::Committed;
 bool SharedVendorCurrency(unsigned id){return id!=383080&&id!=383081&&(id==0||id==43307||id==43308||id==975001);}
 CheckoutResult PrepareSettlement(unsigned r,unsigned a,std::vector<Mutation> const& changes,Checkout& c,ReserveRequest reserve={}){c.Reserve=reserve;assert(r==52&&a==1);if(!available)return CheckoutResult::Unavailable;if(!migrated)return CheckoutResult::Legacy;
 return PlanOperation(balances,changes,{},c.Plan)==OperationResult::Ready?CheckoutResult::Ready:CheckoutResult::Rejected;}
 bool AppendCheckout(CharacterDatabaseTransaction,Checkout const&){return appendOK;}
 SettlementResult CommitSettlement(CharacterDatabaseTransaction,Checkout const& c){if(outcome==SettlementResult::Committed){committed=true;assert(c.Reserve.BoundCredit==7);assert(CharacterDatabase.last->statements.size()==2);assert(CharacterDatabase.last->statements[0]->values.at(7)==7);assert(CharacterDatabase.last->statements[1]->values.at(3)==7);for(auto const& row:c.Plan.Rows)balances[row.Change.Currency]=row.After;}return outcome;}
 void NotifyWalletChanged(Session&){assert(committed);++notified;}
}
'''
tests=r'''
int main(){using namespace Area52::Wallet;
 auto reset=[](){CharacterDatabase.readable=true;CharacterDatabase.row.field.value=7;committed=false;appendOK=storeOK=migrated=available=true;notified=0;outcome=SettlementResult::Committed;scripts={};balances={{0,{100,0}},{975001,{50,0}}};};
 reset();Player p;Item item;ItemExtendedCostEntry cost;
 assert(RefundVendorItem(p,item,cost)&&p.removed&&!item.refundable&&p.success==1&&p.notices==2&&!p.recovery);
 assert(balances[0].Value==110&&balances[975001].Value==70&&balances[43308].Value==5&&balances[43307].Value==3&&!balances.contains(383080)&&scripts.calls==1&&notified==1);
 for(int mode=0;mode<3;++mode){reset();Player p;Item i;if(mode==0)p.area52=false;else if(mode==1)p.session.bot=true;else migrated=false;
 assert(!RefundVendorItem(p,i,cost)&&!p.removed&&p.success==0&&scripts.calls==0);}
 reset();Player full;full.room=false;Item a;assert(RefundVendorItem(full,a,cost)&&full.errors==1&&!full.removed&&!committed);
 reset();balances[975001].Value=UINT64_MAX;Player overflow;Item b;assert(RefundVendorItem(overflow,b,cost)&&!overflow.removed&&overflow.errors==1);
 reset();available=false;Player unreadable;Item c;assert(RefundVendorItem(unreadable,c,cost)&&!unreadable.removed&&unreadable.errors==1);
 for(int mode=0;mode<4;++mode){reset();Player p;Item i;if(mode==0)storeOK=false;if(mode==1)p.snapshot=false;if(mode==2)appendOK=false;if(mode==3)outcome=SettlementResult::Unresolved;
 assert(RefundVendorItem(p,i,cost)&&p.recovery&&p.session.kicked&&p.success==0&&!committed&&notified==0);}
 reset();scripts.adjustment=2;Player changed;Item d;assert(RefundVendorItem(changed,d,cost)&&balances[0].Value==112&&scripts.calls==1);
 reset();scripts.adjustment=-10;Player blocked;Item e;assert(RefundVendorItem(blocked,e,cost)&&!blocked.removed&&blocked.errors==1);
 reset();CharacterDatabase.readable=false;Player missing;Item g;assert(RefundVendorItem(missing,g,cost)&&missing.errors==1&&!missing.removed);
 reset();CharacterDatabase.row.field.value=21;Player excessive;Item h;assert(RefundVendorItem(excessive,h,cost)&&excessive.errors==1&&!excessive.removed);
 reset();Player pending;pending.recovery=true;Item f;assert(RefundVendorItem(pending,f,cost)&&!pending.removed);
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(stub+s+tests)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS actual wallet refund orchestration adapter: credits, physical returns, Essence isolation, overflow, hook adjustment, rejected/unresolved delivery and no success before commit. Native merchant/refund session remains separate.')
