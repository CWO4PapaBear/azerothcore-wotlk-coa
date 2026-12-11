from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/Area52WalletNewCharacter.cpp').read_text()
s='\n'.join(line for line in s.splitlines() if not line.startswith('#include'))
stub=r'''
#include "Area52WalletOperation.h"
#include <cassert>
#include <map>
#include <vector>
constexpr unsigned PLAYER_SLOT_END=4,INVENTORY_SLOT_BAG_0=255;
struct Item {unsigned entry,count;bool bag=false;bool IsBag(){return bag;}unsigned GetEntry(){return entry;}unsigned GetCount(){return count;}};
struct Bag:Item {unsigned GetBagSize(){return 0;}};
struct Session {bool bot=false;bool IsBot(){return bot;}unsigned GetAccountId(){return 1;}};
struct Player {Session session;bool world=false,area=true,recovery=false;unsigned money=100,honor=5,arena=2;std::map<unsigned,Item*> items;
 auto* GetSession(){return &session;}bool IsInWorld(){return world;}bool RequiresWalletRecovery(){return recovery;}
 unsigned GetMoney(){return money;}unsigned GetHonorPoints(){return honor;}unsigned GetArenaPoints(){return arena;}
 Item* GetItemByPos(unsigned bag,unsigned slot){auto it=items.find((bag<<8)|slot);return it==items.end()?nullptr:it->second;}
 void DestroyItem(unsigned bag,unsigned slot,bool){items.erase((bag<<8)|slot);}
 void SetMoney(unsigned v){money=v;}void SetHonorPoints(unsigned v){honor=v;}void SetArenaPoints(unsigned v){arena=v;}
};
namespace AscensionFreePick {bool Applies(Player* p){return p->area;}}
struct Config {bool enabled=true;template<class T>T GetOption(char const*,T){return enabled;}} config;
auto* sConfigMgr=&config;
struct {struct {unsigned Realm=52;}Id;}realm;
namespace Area52::Wallet {
 bool RuntimeReady(){return true;} bool RuntimeEnabled(){return config.enabled;}
 enum class CheckoutResult {Legacy,Ready,Rejected,Unavailable};
 struct Checkout {OperationPlan Plan;};
 bool ready=true,migrated=true;std::map<std::uint32_t,Balance> balances;
 bool CurrencyCatalogReady(){return ready;}
 bool IsSharedItemCurrency(unsigned id){return id==975001;}
 CheckoutResult PrepareSettlement(unsigned r,unsigned a,std::vector<Mutation> const& changes,Checkout& c){
 assert(r==52&&a==1);if(!migrated)return CheckoutResult::Legacy;
 return PlanOperation(balances,changes,{},c.Plan)==OperationResult::Ready?CheckoutResult::Ready:CheckoutResult::Rejected;}
}
'''
tests=r'''
int main(){using namespace Area52::Wallet;
 auto reset=[](){config.enabled=ready=migrated=true;balances.clear();};
 reset();Player p;Item token{975001,7},essence{383080,2};p.items={{65280,&token},{65281,&essence}};Checkout c;
 assert(PrepareNewCharacter(p,c)==CheckoutResult::Ready&&p.money==0&&p.honor==0&&p.arena==0);
 assert(!p.items.contains(65280)&&p.items.at(65281)==&essence);
 std::map<unsigned,Amount> credits;for(auto const& row:c.Plan.Rows)credits[row.Change.Currency]=row.Change.Credit;
 assert(credits[0]==100&&credits[43308]==5&&credits[43307]==2&&credits[975001]==7&&!credits.contains(383080));
 for(int mode=0;mode<4;++mode){reset();Player p;Checkout c;p.items={{65280,&token}};
 if(mode==0)migrated=false;if(mode==1)p.area=false;if(mode==2)p.session.bot=true;if(mode==3)config.enabled=false;
 assert(PrepareNewCharacter(p,c)==CheckoutResult::Legacy&&p.money==100&&p.items.size()==1);}
 for(int mode=0;mode<4;++mode){reset();Player p;Checkout c;p.items={{65280,&token}};
 if(mode==0)ready=false;if(mode==1)p.world=true;if(mode==2)p.recovery=true;if(mode==3)balances[0]={UINT64_MAX,0};
 assert(PrepareNewCharacter(p,c)==CheckoutResult::Rejected&&p.money==100&&p.items.size()==1);}
 reset();Player empty;empty.money=empty.honor=empty.arena=0;Checkout free;
 assert(PrepareNewCharacter(empty,free)==CheckoutResult::Ready&&free.Plan.Rows.size()==1&&free.Plan.Rows[0].Change.Credit==0);
 reset();Player invalid;Item container{975001,1,true};invalid.items={{65280,&container}};Checkout blocked;
 assert(PrepareNewCharacter(invalid,blocked)==CheckoutResult::Rejected&&invalid.items.size()==1);
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(stub+s+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual new-character grant preparation: gold, points, tagged items, Essence preservation, empty grant receipt, disabled/unmigrated isolation and rejection before mutation')

print('Runtime mode is an explicit caller boundary fixture here; actual startup/reload behavior is qualified separately by area52_account_wallet_runtime.')
