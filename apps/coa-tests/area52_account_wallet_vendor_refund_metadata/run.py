from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
s=s[s.index('inline bool Player::_StoreOrEquipNewItem('):]
s=s[s.index('    if (it)'):]
a=s.index('            if (!bStore)');b=s.index('            auto transaction =',a)
body=s[a:b]
stub=r'''
#include "Area52WalletRefundAllocation.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
constexpr unsigned ITEM_FLAG_ITEM_PURCHASE_RECORD=1,ITEM_FIELD_FLAGS=2,ITEM_FIELD_FLAG_REFUNDABLE=4;
struct Item {unsigned entry=19032,count=1,paid=0,ext=0,recipient=0;bool refundable=false;
 unsigned GetEntry(){return entry;}unsigned GetCount(){return count;}
 void SetFlag(unsigned,unsigned){refundable=true;}void SetRefundRecipient(unsigned v){recipient=v;}
 void SetPaidMoney(unsigned v){paid=v;}void SetPaidExtendedCost(unsigned v){ext=v;}
 unsigned GetGUID(){return entry;}};
struct Proto {bool HasFlag(unsigned){return true;}unsigned GetMaxStackSize(){return 1;}};
struct Vendor {unsigned ExtendedCost=1003;};
struct Guid {unsigned GetCounter(){return 3;}};
struct Session {void KickPlayer(char const*){}} session;
struct Position {unsigned pos;};
struct Checkout {Area52::Wallet::OperationPlan Plan;};
struct Player {
 std::vector<Item> items=std::vector<Item>(2);bool recovery=false;
 void AutoUnequipOffhandIfNeed(){} Guid GetGUID(){return {};}
 void AddRefundReference(unsigned){} void RequireWalletRecovery(){recovery=true;}
 Session* GetSession(){return &session;}Item* GetItemByPos(unsigned pos){return &items.at(pos);}
 bool run() {
 [[maybe_unused]] bool bStore=true,walletRefundable=true;
 [[maybe_unused]] unsigned item=19032,price=25,count=2;
 [[maybe_unused]] Proto proto,*pProto=&proto;[[maybe_unused]] Vendor vendor,*crItem=&vendor;
 [[maybe_unused]] Item* it=&items[1];
 [[maybe_unused]] std::vector<Position> vDest{{0},{1}};
 Checkout walletCheckout{{{{{0,23,0},{1000,0},{977,1}}}}};
 std::vector<std::uint32_t> refundGold;
 assert(Area52::Wallet::AllocateRefundGold(walletCheckout.Plan,count,refundGold));
'''
tail=r'''
 return true;
 }
};
int main(){Player p;assert(p.run()&&!p.recovery);
 assert(p.items[0].refundable&&p.items[1].refundable);
 assert(p.items[0].paid==12&&p.items[1].paid==11);
 assert(p.items[0].ext==1003&&p.items[1].ext==1003);
 assert(p.items[0].recipient==3&&p.items[1].recipient==3);
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(stub+body+tail)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual native purchase metadata block: both items refundable, exact adjusted debit distributed, per-item extended cost preserved')
