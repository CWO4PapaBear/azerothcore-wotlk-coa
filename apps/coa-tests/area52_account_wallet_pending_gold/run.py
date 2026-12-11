from pathlib import Path
import subprocess,tempfile,os
root=Path(__file__).resolve().parents[3]
text=Path(os.environ.get('WALLET_PLAYER_SOURCE',root/'src/server/game/Entities/Player/Player.cpp')).read_text()
a=text.index('bool Player::ModifyMoney(');b=text.index('\nUnit* Player::GetSelectedUnit()',a)
body=text[a:b]
source=r'''
#include <cstdint>
#include <cassert>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr uint32 MAX_MONEY_AMOUNT=2147483647;
constexpr int CONFIG_TRIAL_MONEY_CAP=1,EQUIP_ERR_TOO_MUCH_GOLD=1;
struct Player;
namespace Area52::Wallet {
enum class QueueResult {Legacy,Queued,Rejected};
bool used=false;QueueResult outcome=QueueResult::Queued;
QueueResult ModifyGold(Player&,int32,bool){used=true;return outcome;}
}
struct Session{bool IsTrialAccount(){return false;}};
struct Player{uint32 money=MAX_MONEY_AMOUNT;Session session;
uint32 GetMoney(){return money;}void SetMoney(uint32 v){money=v;}
Session* GetSession(){return &session;}void SendEquipError(int,void*,void*){}
bool ModifyMoney(int32,bool=true);
};
struct Scripts{void OnPlayerMoneyChanged(Player*,int32&){} } scripts;
auto* sScriptMgr=&scripts;
struct World{uint32 getIntConfig(int){return 0;}} world;
auto* sWorld=&world;
'''+body+r'''
int main(){
Player p;assert(p.ModifyMoney(100));assert(Area52::Wallet::used);
assert(p.money==MAX_MONEY_AMOUNT);
Area52::Wallet::outcome=Area52::Wallet::QueueResult::Rejected;
assert(!p.ModifyMoney(1));assert(p.money==MAX_MONEY_AMOUNT);
Area52::Wallet::outcome=Area52::Wallet::QueueResult::Legacy;
p.money=100;assert(p.ModifyMoney(25));assert(p.money==125);
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(source)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual ModifyMoney dispatch: shared ledger bypasses legacy cap, rejection does not mutate projection, legacy unchanged')
