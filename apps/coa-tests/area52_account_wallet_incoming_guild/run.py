from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'incoming-currency-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/game/Guilds'
s=(stage/'Guild.cpp').read_text();a=s.index('bool Guild::_DoItemsMove(');b=s.index('\nvoid Guild::_SendBankContent',a);body=s[a:b]
source=r'''
#include "Area52WalletBoundReserve.h"
#include <cassert>
#include <map>
#include <vector>
#include <memory>
using uint32=std::uint32_t;using uint64=std::uint64_t;
inline bool shared=true,prepare=true,append=true,guard=true,commit=true;inline int stores=0,deletes=0,removes=0,notifications=0,known=0,reloads=0,commits=0;
struct Tx{};using CharacterDatabaseTransaction=std::shared_ptr<Tx>;struct DB{auto BeginTransaction(){return std::make_shared<Tx>();}void CommitTransaction(CharacterDatabaseTransaction){++commits;}}CharacterDatabase;
struct Guid{uint32 GetCounter(){return 1;}};
struct Item{uint32 entry,count;uint32 GetEntry(){return entry;}uint32 GetCount(){return count;}Guid GetGUID(){return {};}
void DeleteFromInventoryDB(CharacterDatabaseTransaction){}static void DeleteFromDB(CharacterDatabaseTransaction,uint32){++deletes;}};
struct Session{uint32 GetAccountId(){return 7;}void KickPlayer(char const*){}};
struct Player{Session session;bool recovery=false;Session*GetSession(){return &session;}bool GetAccountWalletState(){return shared;}void RequireWalletRecovery(){recovery=true;}
void AddKnownCurrency(uint32){++known;}void ItemAddedQuestCheck(uint32,uint32){}};
struct MoveItemData{Player*player;bool bank;Item*item;Item*clone=nullptr;bool capacity=false;
Item*GetItem(bool split=false){return split?clone:item;}Player*GetPlayer(){return player;}bool IsBank(){return bank;}
bool CanStore(Item*,bool,bool){return capacity;}void LogAction(MoveItemData*){}void LogBankEvent(CharacterDatabaseTransaction,MoveItemData*,uint32){}
void RemoveItem(CharacterDatabaseTransaction,MoveItemData*,uint32 split=0){++removes;if(split)item->count-=split;else item=nullptr;}
Item*StoreItem(CharacterDatabaseTransaction,Item*p){++stores;item=p;return p;}};
struct Realm{struct{uint32 Realm=52;}Id;}realm;
namespace Area52::Wallet{enum class CheckoutResult{Ready,Rejected};enum class SettlementResult{Committed,Rejected};struct Mutation{uint32 Currency;Amount Debit,Credit;};struct Checkout{};inline std::vector<Mutation>changes;inline ReserveRequest request;
bool UsesSharedCurrency(Player&,uint32 e){return shared&&(e==BazaarToken||e==375250);}
CheckoutResult PrepareSettlement(uint32,uint32,std::vector<Mutation>m,Checkout&,ReserveRequest r){changes=m;request=r;return prepare?CheckoutResult::Ready:CheckoutResult::Rejected;}
bool AppendCheckout(CharacterDatabaseTransaction,Checkout&){return append;}bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction,Checkout&){return guard;}
SettlementResult CommitSettlement(CharacterDatabaseTransaction,Checkout&){++commits;return commit?SettlementResult::Committed:SettlementResult::Rejected;}
void NotifyWalletChanged(Session&){assert(commit);++notifications;}}
struct Guild{bool m_walletBankRecovery=false;bool _RecoverWalletBank(){++reloads;return true;}bool _DoItemsMove(MoveItemData*,MoveItemData*,bool,uint32=0);};
'''+body+r'''
void reset(){shared=prepare=append=guard=commit=true;stores=deletes=removes=notifications=known=reloads=commits=0;Area52::Wallet::changes.clear();}
int main(){using namespace Area52::Wallet;Guild guild;
for(uint32 currency:{BazaarToken,375250u}){reset();Player p;MoveItemData from{&p,true,new Item{currency,10}},to{&p,false,nullptr};assert(guild._DoItemsMove(&from,&to,false));assert(!stores&&deletes==1&&removes==1&&commits==1&&known==1&&notifications==1&&!to.item&&changes[0].Currency==currency&&changes[0].Credit==10&&!request.PhysicalCredit);}
reset();{Player p;MoveItemData from{&p,true,new Item{BazaarToken,10},new Item{BazaarToken,3}},to{&p,false,nullptr};assert(guild._DoItemsMove(&from,&to,false,3));assert(from.item->count==7&&changes[0].Credit==3&&!stores);delete from.item;}
for(int failure=0;failure<4;++failure){reset();Player p;MoveItemData from{&p,true,new Item{BazaarToken,10}},to{&p,false,nullptr};if(failure==0)prepare=false;if(failure==1)append=false;if(failure==2)guard=false;if(failure==3)commit=false;assert(!guild._DoItemsMove(&from,&to,false));assert(!known&&!notifications);if(failure<2){assert(!removes);delete from.item;}else assert(p.recovery&&guild.m_walletBankRecovery&&reloads);}
reset();{Player p;MoveItemData from{&p,true,new Item{375250,10}},to{&p,false,new Item{BazaarToken,4}};from.capacity=true;assert(guild._DoItemsMove(&from,&to,true));assert(request.PhysicalDebit==4&&changes[0].Credit==10&&stores==1);delete from.item;}
reset();shared=false;{Player p;MoveItemData from{&p,true,new Item{375250,10}},to{&p,false,nullptr};to.capacity=true;assert(guild._DoItemsMove(&from,&to,false));assert(stores==1&&!deletes&&!known);delete to.item;}
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(source);subprocess.run(['c++','-std=c++20','-I',str(stage),'-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Guild item transaction: incoming wallet conversion, full inventory, split/swap, debit provenance, failed append/guard/commit recovery and legacy storage')
