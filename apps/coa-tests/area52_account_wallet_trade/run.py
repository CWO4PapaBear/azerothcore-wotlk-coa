from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = '\n'.join(line for line in (root/'src/server/coa/Area52WalletTrade.cpp').read_text().splitlines()
                   if not line.startswith('#include'))
stub = r'''
#include <cassert>
#include <cstdint>
#include <limits>
#include <map>
#include <memory>
#include <string>
#include <vector>
#include "Area52WalletOperation.h"
#include "Area52WalletBoundReserve.h"
namespace Area52::Wallet {
using BalanceSnapshot=std::map<std::uint32_t,Balance>;
enum class CheckoutResult { Legacy, Ready, Rejected, Unavailable };
struct Checkout {unsigned Realm=0,Account=0;std::string Operation;OperationPlan Plan;ReserveRequest Reserve;};
struct TradeWalletPlan {bool FirstShared=false,SecondShared=false;std::vector<Checkout> Checkouts;};
inline std::map<unsigned,BalanceSnapshot> wallets;
inline bool available=true;
CheckoutResult PrepareSettlement(unsigned realm,unsigned account,std::vector<Mutation> const& changes,Checkout& out,ReserveRequest reserve={}){
 if(!available)return CheckoutResult::Unavailable;
 if(!wallets.contains(account))return CheckoutResult::Legacy;
 Checkout value;value.Realm=realm;value.Account=account;value.Operation=std::string(32,'a');
 if(PlanOperation(wallets.at(account),changes,{},value.Plan)!=OperationResult::Ready)return CheckoutResult::Rejected;
 value.Reserve=reserve;out=std::move(value);return CheckoutResult::Ready;
}}
struct Session {unsigned account;bool bot=false,trial=false;unsigned GetAccountId(){return account;}
 bool IsBot(){return bot;}bool IsTrialAccount(){return trial;}};
using TradeSlots=std::uint8_t;
constexpr unsigned TRADE_SLOT_TRADED_COUNT=6;
struct Item {unsigned entry=975001,count=0;unsigned GetEntry(){return entry;}unsigned GetCount(){return count;}};
struct TradeData {Item* item=nullptr;Item* GetItem(TradeSlots slot){return slot==0?item:nullptr;}};
struct Player {Session session;TradeData trade;TradeData* GetTradeData(){return &trade;}bool recovery=false,freepick=true;Session* GetSession(){return &session;}
 bool RequiresWalletRecovery(){return recovery;}};
namespace AscensionFreePick {bool Applies(Player* p){return p->freepick;}}
namespace Area52::Wallet {bool UsesSharedCurrency(Player& p,unsigned currency){return p.freepick && !p.session.bot && wallets.contains(p.session.account) && (currency==975001 || currency==0);}}
struct Realm {struct{unsigned Realm=52;}Id;}realm;
enum {CONFIG_TRIAL_MONEY_CAP};
struct World {unsigned cap=0;unsigned getIntConfig(int){return cap;}}world;
auto* sWorld=&world;
struct Scripts {unsigned calls=0;int debitAdjustment=0,creditAdjustment=0;
 void OnPlayerMoneyChanged(Player*,std::int32_t& amount){++calls;amount+=amount<0?debitAdjustment:creditAdjustment;}}scripts;
auto* sScriptMgr=&scripts;
'''
tests = r'''
int main(){
 using namespace Area52::Wallet;
 Player first{{1},{}},second{{2},{}};TradeWalletPlan plan;
 wallets[1]={{0,{100,0}}};wallets[2]={{0,{20,0}}};
 assert(CheckTradeGold(first,100)==CheckoutResult::Ready);
 assert(CheckTradeGold(first,101)==CheckoutResult::Rejected);
 assert(PrepareTradeWallet(first,second,25,5,false,plan)==CheckoutResult::Ready);
 assert(plan.FirstShared&&plan.SecondShared&&plan.Checkouts.size()==2&&scripts.calls==0);
 assert(plan.Checkouts[0].Plan.Rows[0].After.Value==80);
 assert(plan.Checkouts[1].Plan.Rows[0].After.Value==40);
 assert(PrepareTradeWallet(first,second,25,5,true,plan)==CheckoutResult::Ready&&scripts.calls==4);
 assert(PrepareTradeWallet(first,second,101,5,true,plan)==CheckoutResult::Rejected);
 second.session.trial=true;world.cap=30;
 assert(PrepareTradeWallet(first,second,25,5,false,plan)==CheckoutResult::Rejected);
 second.session.trial=false;world.cap=0;
 wallets[2][0]={MaximumBalance,0};
 assert(PrepareTradeWallet(first,second,25,0,false,plan)==CheckoutResult::Rejected);
 wallets[2][0]={20,0};available=false;
 assert(PrepareTradeWallet(first,second,25,0,false,plan)==CheckoutResult::Unavailable);
 available=true;first.recovery=true;
 assert(CheckTradeGold(first,1)==CheckoutResult::Rejected);
 assert(PrepareTradeWallet(first,second,25,0,false,plan)==CheckoutResult::Rejected);
 first.recovery=false;wallets.erase(2);
 assert(PrepareTradeWallet(first,second,25,0,false,plan)==CheckoutResult::Ready);
 assert(plan.FirstShared&&!plan.SecondShared&&plan.Checkouts.size()==1);
 wallets.erase(1);
 assert(PrepareTradeWallet(first,second,25,0,false,plan)==CheckoutResult::Legacy);
 wallets[1]={{0,{100,0}}};second.session.account=1;
 assert(PrepareTradeWallet(first,second,25,5,false,plan)==CheckoutResult::Ready);
 assert(plan.Checkouts.size()==1&&plan.Checkouts[0].Plan.Rows[0].After.Value==100);
 second.session.account=2;wallets[2]={{0,{20,0}}};scripts.debitAdjustment=-1;
 assert(PrepareTradeWallet(first,second,25,0,true,plan)==CheckoutResult::Ready);
 assert(plan.Checkouts[0].Plan.Rows[0].After.Value==74);
 assert(plan.Checkouts[1].Plan.Rows[0].After.Value==45);
 scripts.debitAdjustment=0;
 Item outgoing{975001,4},incoming{975001,2};first.trade.item=&outgoing;second.trade.item=&incoming;
 assert(PrepareTradeWallet(first,second,0,0,false,plan)==CheckoutResult::Ready);
 assert(plan.Checkouts[0].Reserve.Intent==ReserveIntent::Transfer && plan.Checkouts[0].Reserve.PhysicalDebit==4 && plan.Checkouts[0].Reserve.PhysicalCredit==0);
 assert(plan.Checkouts[1].Reserve.PhysicalDebit==2 && plan.Checkouts[1].Reserve.PhysicalCredit==0);
 assert(plan.Checkouts[0].Plan.Rows.size()==1 && plan.Checkouts[1].Plan.Rows.size()==1);
 assert(plan.Checkouts[0].Plan.Rows[0].Change.Currency==BazaarToken && plan.Checkouts[0].Plan.Rows[0].After.Value==2);
 assert(plan.Checkouts[1].Plan.Rows[0].Change.Currency==BazaarToken && plan.Checkouts[1].Plan.Rows[0].After.Value==4);
 first.freepick=false;second.freepick=false;
 assert(PrepareTradeWallet(first,second,25,0,true,plan)==CheckoutResult::Legacy);
}
'''
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(stub+'\n'+source+'\n'+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),
                    str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS actual trade wallet planner: affordability, conservation, account grouping, caps, hooks and isolation; native item exchange remains separate')
