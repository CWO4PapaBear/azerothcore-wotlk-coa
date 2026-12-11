from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
a=s.index('bool Player::AppendInventoryAndGoldSnapshot('); b=s.index('    for (Item* item : m_itemUpdateQueue)',a)
snapshot=s[a:b]+'    ++writes; return true;\n}\n'
start=s.index('void Player::SaveInventoryAndGoldToDB(');end=s.index('\nvoid Player::SaveGoldToDB(',start);inventory=s[start:end]
code=r'''
#include <memory>
#include <cassert>
struct Tx{bool valid=true; void Invalidate(){valid=false;}};using CharacterDatabaseTransaction=std::shared_ptr<Tx>;
inline int writes=0;inline bool held=false;constexpr int DELAYED_SAVE_PLAYER=1;
struct Player{bool recovery=false;bool RequiresWalletRecovery(){return recovery;}void ScheduleDelayedOperation(int){}void _SaveInventory(CharacterDatabaseTransaction){++writes;}void SaveGoldToDB(CharacterDatabaseTransaction,bool){++writes;}bool AppendInventoryAndGoldSnapshot(CharacterDatabaseTransaction);void SaveInventoryAndGoldToDB(CharacterDatabaseTransaction);};
namespace Area52::Wallet {bool IsPendingHeld(Player&){return held;}}
namespace AscensionItemRecovery{inline void(*Flush)(Player*,CharacterDatabaseTransaction)=nullptr;}
'''+snapshot+inventory+r'''
int main(){
for(bool snapshot:{false,true}){
 Player p;p.recovery=true;auto t=std::make_shared<Tx>();
 if(snapshot)assert(!p.AppendInventoryAndGoldSnapshot(t));else p.SaveInventoryAndGoldToDB(t);
 assert(!t->valid);assert(writes==0);
 p.recovery=false;held=true;t=std::make_shared<Tx>();
 if(snapshot)assert(!p.AppendInventoryAndGoldSnapshot(t));else p.SaveInventoryAndGoldToDB(t);
 assert(!t->valid&&writes==0);held=false;
}
Player p;assert(!p.AppendInventoryAndGoldSnapshot({}));auto t=std::make_shared<Tx>();assert(p.AppendInventoryAndGoldSnapshot(t));assert(t->valid&&writes==1);p.SaveInventoryAndGoldToDB(t);assert(t->valid&&writes==3);
}
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual save entry guards: recovery/held invalidation; null snapshot refusal; normal persistence seam')
