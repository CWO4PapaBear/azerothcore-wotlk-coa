from pathlib import Path
import subprocess,tempfile

root=Path(__file__).resolve().parents[3]
source=(root/'src/server/coa/Area52WalletBazaarDeposit.cpp').read_text()
body=source[source.index('namespace Area52::Wallet'):]
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 code=r'''
#include "Area52WalletAmount.h"
#include <cassert>
#include <memory>
#include <future>
#include <vector>
using uint32=unsigned;
bool enabled=true,flushed=true,resolved=true,snapshot=true,saveok=true,append=true,guard=true;
int moved=0,deleted=0,kicks=0,notified=0,commits=0,saves=0;
struct Guid { unsigned value; unsigned GetCounter()const{return value;} bool operator!=(Guid const& o)const{return value!=o.value;} };
struct Session { bool bot=false; bool IsBot(){return bot;} unsigned GetAccountId(){return 42;} void KickPlayer(char const*){++kicks;} };
struct Item { unsigned entry=975001,count=20,owner=19,bag=0,slot=24,random=0;bool trade=false,wrapped=false;~Item(){++deleted;}
 unsigned GetEntry(){return entry;} unsigned GetCount(){return count;} Guid GetGUID(){return {123};} Guid GetOwnerGUID(){return {owner};}
 bool IsInTrade(){return trade;}bool IsWrapped(){return wrapped;}unsigned GetItemRandomPropertyId(){return random;}unsigned GetBagSlot(){return bag;}unsigned GetSlot(){return slot;}
};
struct Transaction {std::vector<std::string> sql;template<class...T>void Append(char const* s,T...){sql.emplace_back(s);} };
using Tx=std::shared_ptr<Transaction>;
struct Player { Session session;Item* item=nullptr;bool state=true,recovery=false,teleport=false,usable=true;
 Guid GetGUID(){return {19};} Session* GetSession(){return &session;}bool GetAccountWalletState(){return state;}bool RequiresWalletRecovery(){return recovery;}
 bool IsBeingTeleportedFar(){return teleport;}void RequireWalletRecovery(){recovery=true;}Item* GetUseableItemByPos(unsigned,unsigned){return usable?item:nullptr;}
 bool AppendInventoryAndGoldSnapshot(Tx){return snapshot;}void MoveItemFromInventory(unsigned,unsigned,bool){assert(commits>0);++moved;item=nullptr;}
};
namespace AscensionFreePick {bool Applies(Player*){return enabled;}}
struct ChatHandler { ChatHandler(Session*){}template<class...T>void SendSysMessage(T...){}template<class...T>void PSendSysMessage(T...){} };
struct Database { Tx BeginTransaction(){return std::make_shared<Transaction>();}struct Callback{std::future<bool>m_future;};Callback AsyncCommitTransaction(Tx){++saves;std::promise<bool>p;p.set_value(saveok);return {p.get_future()};} } CharacterDatabase;
struct {struct {unsigned Realm=52;}Id;}realm;
namespace Area52::Wallet {
constexpr unsigned BazaarToken=975001;
enum class CheckoutResult{Ready,Rejected}; enum class SettlementResult{Committed,Rejected,Unresolved};enum class ReserveIntent{ClaimEscrow};
struct ReserveRequest{ReserveIntent intent;unsigned zero,debit,other;};struct Mutation{unsigned currency;Amount debit,credit;};struct Checkout{};
CheckoutResult ready=CheckoutResult::Ready;SettlementResult result=SettlementResult::Committed;
Amount balance=100,physical=20,credit=0;unsigned reserved=7;
bool FlushPending(Player&){return flushed;}bool ResolvePending(Player&,bool){return resolved;}
CheckoutResult PrepareSettlement(unsigned r,unsigned a,std::vector<Mutation>v,Checkout&,ReserveRequest request){
 assert(r==52&&a==42&&v.size()==1&&v[0].currency==BazaarToken&&v[0].debit==0);
 credit=v[0].credit;assert(request.debit==credit&&request.zero==0&&request.other==0);
 Amount next;if(credit>physical||Apply(balance,0,credit,next)!=Result::Success)return CheckoutResult::Rejected;return ready;
}
bool AppendCheckout(Tx,Checkout const&){return append;}bool AppendPhysicalOwnershipGuard(Tx,Checkout const&){return guard;}
SettlementResult CommitSettlement(Tx t,Checkout const&){++commits;assert(moved==0&&deleted==0);assert(t->sql.size()==9);if(result==SettlementResult::Committed){balance+=credit;physical-=credit;}return result;}
void NotifyWalletChanged(Session&){++notified;}
}
'''+body+r'''
void reset(){using namespace Area52::Wallet;enabled=flushed=resolved=snapshot=saveok=append=guard=true;moved=deleted=kicks=notified=commits=saves=0;ready=CheckoutResult::Ready;result=SettlementResult::Committed;balance=100;physical=20;}
int main(){using namespace Area52::Wallet;
 for(int scenario=0;scenario<22;++scenario){reset();Player p;auto*i=new Item;p.item=i;
  switch(scenario){case 0:i->entry=1;break;case 1:enabled=false;break;case 2:p.state=false;break;case 3:p.recovery=true;break;
  case 4:p.teleport=true;break;case 5:p.session.bot=true;break;case 6:i->owner=20;break;case 7:i->trade=true;break;
  case 8:i->wrapped=true;break;case 9:i->count=0;break;case 10:i->random=1;break;case 11:p.usable=false;break;
  case 12:flushed=false;break;case 13:snapshot=false;break;case 14:saveok=false;break;case 15:resolved=false;break;
  case 16:ready=CheckoutResult::Rejected;break;case 17:append=false;break;case 18:guard=false;break;
  case 19:result=SettlementResult::Rejected;break;case 20:result=SettlementResult::Unresolved;break;case 21:balance=MaximumBalance;break;}
  Amount before=balance;assert(DepositBazaarTokens(p,*i)==(scenario>1));assert(balance==before&&physical==20&&moved==0&&notified==0&&deleted==0);
  assert(kicks==((scenario>=13&&scenario<=15)||scenario==20));delete i;
 }
 reset();Player p;auto*i=new Item;p.item=i;assert(DepositBazaarTokens(p,*i));assert(balance==120&&physical==0&&reserved==7&&moved==1&&deleted==1&&notified==1&&saves==1&&kicks==0);
}
'''
 (p/'test.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('Actual deposit function: 22 rejection/recovery paths and committed physical-to-wallet conversion; persistence/session boundaries adapted.')
