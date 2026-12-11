from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'incoming-trade-receipt-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/coa'
source='\n'.join(l for l in (stage/'Area52WalletTrade.cpp').read_text().splitlines() if not l.startswith('#include'))
stub=r'''
#include "Area52WalletBoundReserve.h"
#include "Area52WalletOperation.h"
#include <cassert>
#include <map>
#include <string>
#include <vector>
using namespace Area52::Wallet;
constexpr int TRADE_SLOT_TRADED_COUNT=6;using TradeSlots=int;
struct Item{uint32_t entry,count;uint32_t GetEntry(){return entry;}uint32_t GetCount(){return count;}};
struct Trade{Item*items[6]{};Item*GetItem(int i){return items[i];}};
struct Session{unsigned account;bool bot=false,trial=false;unsigned GetAccountId(){return account;}bool IsBot(){return bot;}bool IsTrialAccount(){return trial;}};
struct Player{Session session;Trade trade;bool recovery=false,freepick=true;Session*GetSession(){return &session;}Trade*GetTradeData(){return &trade;}bool RequiresWalletRecovery(){return recovery;}};
namespace AscensionFreePick{bool Applies(Player*p){return p->freepick;}}
struct Realm{struct{unsigned Realm=52;}Id;}realm;
constexpr int CONFIG_TRIAL_MONEY_CAP=0;struct World{unsigned cap=0;unsigned getIntConfig(int){return cap;}}world;auto*sWorld=&world;
struct Scripts{void OnPlayerMoneyChanged(Player*,int32_t&) {}}scripts;auto*sScriptMgr=&scripts;
namespace Area52::Wallet{
enum class CheckoutResult{Legacy,Ready,Rejected,Unavailable};
struct Checkout{unsigned Realm=0,Account=0;OperationPlan Plan;BoundReservePlan Reserve;};struct TradeWalletPlan{bool FirstShared=false,SecondShared=false;std::vector<Checkout>Checkouts;};
std::map<unsigned,std::map<uint32_t,Balance>> wallets;std::map<unsigned,Amount>physical,reserves;
bool UsesSharedCurrency(Player&p,uint32_t entry){return p.freepick&&wallets.contains(p.session.account)&&(entry==BazaarToken||entry==375250);}
CheckoutResult PrepareSettlement(unsigned realm,unsigned account,std::vector<Mutation>const& changes,Checkout&out,ReserveRequest request={}){
if(!wallets.contains(account))return CheckoutResult::Legacy;Checkout candidate;candidate.Realm=realm;candidate.Account=account;
if(PlanOperation(wallets[account],changes,{},candidate.Plan)!=OperationResult::Ready)return CheckoutResult::Rejected;
Amount debit=0,credit=0;for(auto const&m:changes)if(m.Currency==BazaarToken){debit=m.Debit;credit=m.Credit;}
if(debit||credit||request.PhysicalDebit||request.PhysicalCredit)
if(!PlanBoundReserve(wallets[account][BazaarToken].Value,physical[account],reserves[account],0,debit,credit,request,true,candidate.Reserve))return CheckoutResult::Rejected;
out=candidate;return CheckoutResult::Ready;}}
'''
tests=r'''
int main(){Player a{{1}},b{{2}};TradeWalletPlan plan;wallets[1]={{0,{100,0}}};wallets[2]={{0,{20,0}}};Item tokens{BazaarToken,10},runes{375250,7};a.trade.items[0]=&tokens;b.trade.items[0]=&runes;physical[1]=10;reserves[1]=0;
assert(PrepareTradeWallet(a,b,0,0,true,plan)==CheckoutResult::Ready&&plan.Checkouts.size()==2);
assert(plan.Checkouts[0].Plan.Rows[0].Change.Currency==375250&&plan.Checkouts[0].Plan.Rows[0].After.Value==7);
assert(plan.Checkouts[0].Reserve.PhysicalDebit==10&&plan.Checkouts[0].Reserve.PhysicalCredit==0);
assert(plan.Checkouts[1].Plan.Rows[0].Change.Currency==BazaarToken&&plan.Checkouts[1].Plan.Rows[0].After.Value==10&&plan.Checkouts[1].Reserve.PhysicalCredit==0);
reserves[1]=10;assert(PrepareTradeWallet(a,b,0,0,false,plan)==CheckoutResult::Rejected);
b.session.account=1;assert(PrepareTradeWallet(a,b,0,0,true,plan)==CheckoutResult::Ready&&plan.Checkouts.size()==1);
assert(plan.Checkouts[0].Reserve.After==10&&plan.Checkouts[0].Reserve.Consumed==0&&plan.Checkouts[0].Reserve.PhysicalDebit==10&&plan.Checkouts[0].Reserve.Held==10);
assert(plan.Checkouts[0].Plan.Rows.size()==2);
assert(PrepareTradeWallet(a,b,5,3,true,plan)==CheckoutResult::Ready);assert(plan.Checkouts[0].Plan.Rows[0].After.Value==100);
b.session.account=2;reserves[1]=0;wallets[2][BazaarToken]={MaximumBalance,0};assert(PrepareTradeWallet(a,b,0,0,false,plan)==CheckoutResult::Rejected);
wallets.erase(2);assert(PrepareTradeWallet(a,b,0,0,false,plan)==CheckoutResult::Ready&&!plan.SecondShared);
wallets[2]={{0,{20,0}}};a.trade.items[0]=&runes;b.trade.items[0]=nullptr;physical[1]=0;
assert(PrepareTradeWallet(a,b,0,0,true,plan)==CheckoutResult::Ready&&plan.FirstShared&&plan.SecondShared);
assert(plan.Checkouts[0].Plan.Rows[0].Change.Currency==0&&!plan.Checkouts[0].Plan.Rows[0].Change.Debit&&!plan.Checkouts[0].Plan.Rows[0].Change.Credit);
assert(plan.Checkouts[1].Plan.Rows[0].Change.Currency==375250&&plan.Checkouts[1].Plan.Rows[0].Change.Credit==7);
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(stub+source+tests);subprocess.run(['c++','-std=c++20','-I',str(stage),'-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual trade planner with native amount/reserve rules: shared incoming currencies, foreign bound rejection, same-account conserved escrow, mixed gold and overflow; handler object persistence separate')

