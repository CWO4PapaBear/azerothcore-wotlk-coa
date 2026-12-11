from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root / 'src/server/coa/Area52WalletVendor.cpp').read_text().split('void AppendVendorRefund')[0] + '}\n'
source = '\n'.join(line for line in source.splitlines() if not line.startswith('#include'))
stub = r'''
#include <cassert>
#include <cstdint>
#include <limits>
#include <map>
#include <string>
#include <vector>
#include "Area52WalletOperation.h"
namespace Area52::Wallet {
enum class CheckoutResult { Legacy, Ready, Rejected, Unavailable };
struct Checkout {unsigned Realm=0,Account=0;std::string Operation;OperationPlan Plan;};
inline std::map<unsigned,std::map<unsigned,Balance>> wallets;
inline bool available=true;
CheckoutResult PrepareSettlement(unsigned realm,unsigned account,std::vector<Mutation> const& changes,Checkout& out){
 if(!available)return CheckoutResult::Unavailable;
 if(!wallets.contains(account))return CheckoutResult::Legacy;
 Checkout value;value.Realm=realm;value.Account=account;
 if(PlanOperation(wallets.at(account),changes,{},value.Plan)!=OperationResult::Ready)return CheckoutResult::Rejected;
 out=std::move(value);return CheckoutResult::Ready;
}}
struct Session {unsigned account=1;bool bot=false;unsigned GetAccountId(){return account;}bool IsBot(){return bot;}};
struct Player {Session session;bool recovery=false,freepick=true;Session* GetSession(){return &session;}
 bool RequiresWalletRecovery(){return recovery;}};
namespace Area52::Wallet {bool IsSharedItemCurrency(std::uint32_t id){return id==975001 || id==375250;}}
namespace AscensionFreePick {bool Applies(Player* p){return p->freepick;}}
struct Realm {struct{unsigned Realm=52;}Id;}realm;
struct ItemTemplate {bool currency=false;bool IsCurrencyToken()const{return currency;}};
struct Objects {std::map<unsigned,ItemTemplate> items;ItemTemplate const* GetItemTemplate(unsigned id){
 auto i=items.find(id);return i==items.end()?nullptr:&i->second;}}objects;
auto* sObjectMgr=&objects;
constexpr unsigned MAX_ITEM_EXTENDED_COST_REQUIREMENTS=5;
struct Extended {unsigned reqhonorpoints=0,reqarenapoints=0,reqitem[5]{},reqitemcount[5]{};};
struct Costs {std::map<unsigned,Extended> rows;Extended const* LookupEntry(unsigned id){
 auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}sItemExtendedCostStore;
struct Scripts {unsigned calls=0;int adjustment=0;
 void OnPlayerMoneyChanged(Player*,std::int32_t& value){++calls;value+=adjustment;}}scripts;
auto* sScriptMgr=&scripts;
'''
tests = r'''
int main(){
 using namespace Area52::Wallet;
 Player player;Checkout checkout;
 objects.items[975001]={true};objects.items[383080]={true};objects.items[2447]={false};
 assert(SharedVendorCurrency(0)&&SharedVendorCurrency(43308)&&SharedVendorCurrency(43307));
 assert(SharedVendorCurrency(975001)&&SharedVendorCurrency(97751)&&SharedVendorCurrency(1297306));
 assert(!SharedVendorCurrency(383080)&&!SharedVendorCurrency(383081)&&!SharedVendorCurrency(2447));
 wallets[1]={{0,{5000000000ULL,4}},{975001,{100,2}},{43308,{30,0}},{43307,{40,0}}};
 assert(CheckVendorCurrency(player,0,4000000000ULL)==CheckoutResult::Ready);
 assert(CheckVendorCurrency(player,0,5000000001ULL)==CheckoutResult::Rejected);
 assert(CheckVendorCurrency(player,383080,1)==CheckoutResult::Legacy);
 assert(PrepareVendorPayment(player,100,0,1,checkout)==CheckoutResult::Ready);
 assert(checkout.Plan.Rows[0].After.Value==4999999900ULL&&scripts.calls==1);
 Extended cost;cost.reqhonorpoints=3;cost.reqarenapoints=4;
 cost.reqitem[0]=975001;cost.reqitemcount[0]=5;
 cost.reqitem[1]=975001;cost.reqitemcount[1]=7;
 cost.reqitem[2]=383080;cost.reqitemcount[2]=1;
 cost.reqitem[3]=2447;cost.reqitemcount[3]=1;
 sItemExtendedCostStore.rows[1]=cost;
 assert(PrepareVendorPayment(player,10,1,2,checkout)==CheckoutResult::Ready);
 std::map<unsigned,std::uint64_t> after;
 for(auto const& row:checkout.Plan.Rows)after[row.Change.Currency]=row.After.Value;
 assert(after.size()==4&&after[0]==4999999990ULL&&after[975001]==76&&after[43308]==24&&after[43307]==32);
 assert(PrepareVendorPayment(player,10,1,9,checkout)==CheckoutResult::Rejected);
 assert(PrepareVendorPayment(player,0,999,1,checkout)==CheckoutResult::Rejected);
 assert(PrepareVendorPayment(player,1,0,0,checkout)==CheckoutResult::Rejected);
 assert(PrepareVendorPayment(player,0x80000000U,0,1,checkout)==CheckoutResult::Rejected);
 sItemExtendedCostStore.rows[1].reqhonorpoints=UINT32_MAX;
 assert(PrepareVendorPayment(player,0,1,2,checkout)==CheckoutResult::Rejected);
 scripts.adjustment=-20;
 assert(PrepareVendorPayment(player,100,0,1,checkout)==CheckoutResult::Ready);
 assert(checkout.Plan.Rows[0].After.Value==4999999880ULL);
 scripts.adjustment=101;
 assert(PrepareVendorPayment(player,100,0,1,checkout)==CheckoutResult::Rejected);
 scripts.adjustment=0;available=false;
 assert(CheckVendorCurrency(player,0,1)==CheckoutResult::Unavailable);
 assert(PrepareVendorPayment(player,1,0,1,checkout)==CheckoutResult::Unavailable);
 available=true;player.recovery=true;
 assert(PrepareVendorPayment(player,1,0,1,checkout)==CheckoutResult::Rejected);
 player.recovery=false;player.session.bot=true;
 assert(PrepareVendorPayment(player,1,0,1,checkout)==CheckoutResult::Legacy);
 player.session.bot=false;player.freepick=false;
 assert(PrepareVendorPayment(player,1,0,1,checkout)==CheckoutResult::Legacy);
 player.freepick=true;wallets.clear();
 assert(PrepareVendorPayment(player,1,0,1,checkout)==CheckoutResult::Legacy);
}
'''
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'test.cpp').write_text(stub + source + tests)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-I', str(root / 'src/server/coa'),
                    str(path / 'test.cpp'), '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('PASS actual vendor payment planner; native delivery and refund lifecycle remain separate gates')
