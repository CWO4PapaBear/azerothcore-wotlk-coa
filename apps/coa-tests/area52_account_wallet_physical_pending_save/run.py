from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'reserve-lifecycle-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/coa'
s=(stage/'Area52WalletPending.cpp').read_text();a=s.index('bool AppendPending(');b=s.index('\nbool IsPendingHeld(',a);pending=s[a:b]
s=((stage/'PlayerStorage.cpp') if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();a=s.index('void Player::SaveGoldToDB(');b=s.index('\nvoid Player::_SaveActions(',a);save=s[a:b]
source=r'''
#include <cassert>
#include <cstdint>
#include <memory>
#include <vector>
using uint32=std::uint32_t;
inline bool appendOk=true,guardOk=true,held=false;inline std::vector<int>order;
struct Statement{template<class T>void SetData(int,T){}};struct Tx{bool valid=true;void Invalidate(){valid=false;}bool IsValid(){return valid;}void Append(Statement*s){order.push_back(1);delete s;}int ObserveCompletion(){return 1;}};using CharacterDatabaseTransaction=std::shared_ptr<Tx>;
using CharacterDatabasePreparedStatement=Statement; constexpr int CHAR_UDP_CHAR_MONEY=0,DELAYED_SAVE_PLAYER=0;
struct DB{Statement*GetPreparedStatement(int){return new Statement;}}CharacterDatabase;
struct Checkout{struct ReservePlan{uint32 PhysicalDebit=0,PhysicalCredit=0;}Reserve;};
struct State{std::weak_ptr<Tx>TransactionRef;std::vector<int>Changes{1},ReserveSteps{1};Checkout Pending,InFlight;int Reserve=0,Completion=0;};
struct Guid{uint32 GetRawValue(){return 1;}};
struct Player{bool recovery=false;std::shared_ptr<State>state=std::make_shared<State>();auto GetAccountWalletState(){return state;}bool RequiresWalletRecovery(){return recovery;}void ScheduleDelayedOperation(int){}uint32 GetPersistentMoney(){return 0;}Guid GetGUID(){return {};}
void SaveGoldToDB(CharacterDatabaseTransaction,bool=false);};
namespace Area52::Wallet{
bool IsPendingHeld(Player&){return held;}bool Recover(Player&p){p.recovery=true;return false;}bool ResolvePending(Player&,bool){return true;}
bool AppendCheckout(CharacterDatabaseTransaction,Checkout const&){order.push_back(2);return appendOk;}
bool AppendPhysicalOwnershipGuard(CharacterDatabaseTransaction,Checkout const&){order.push_back(3);return guardOk;}
'''+pending+'}\n'+save+r'''
void reset(){appendOk=guardOk=true;held=false;order.clear();}
int main(){using namespace Area52::Wallet;
reset();{Player p;p.state->Pending.Reserve.PhysicalDebit=7;auto t=std::make_shared<Tx>();p.SaveGoldToDB(t);assert(!t->valid&&p.recovery&&p.state->Changes.size()==1&&order==std::vector<int>{1});}
reset();{Player p;p.state->Pending.Reserve.PhysicalCredit=7;auto t=std::make_shared<Tx>();order.push_back(0);p.SaveGoldToDB(t,true);assert(t->valid&&!p.recovery&&p.state->Changes.empty()&&p.state->TransactionRef.lock()==t&&order==std::vector<int>({0,1,2,3}));}
reset();{Player p;auto t=std::make_shared<Tx>();p.SaveGoldToDB(t);assert(t->valid&&order==std::vector<int>({1,2,3}));}
for(bool checkoutFailure:{false,true}){reset();Player p;p.state->Pending.Reserve.PhysicalDebit=7;auto t=std::make_shared<Tx>();if(checkoutFailure)appendOk=false;else guardOk=false;p.SaveGoldToDB(t,true);assert(!t->valid&&p.recovery&&!p.state->Changes.empty());}
reset();{Player p;auto t=std::make_shared<Tx>();assert(AppendPending(p,t,true));p.state->Changes.push_back(1);assert(!AppendPending(p,t,true)&&!t->valid);}
reset();held=true;{Player p;auto t=std::make_shared<Tx>();p.SaveGoldToDB(t,true);assert(!t->valid&&order.empty());}
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(source);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual AppendPending and SaveGold: gold-only physical rejection, full inventory then checkout/ownership guard, failure invalidation, repeated transaction conflict')

