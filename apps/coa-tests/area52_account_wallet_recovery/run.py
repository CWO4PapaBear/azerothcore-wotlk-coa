from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
source=Path(os.environ.get('WALLET_RECOVERY_SOURCE',str(root/'modules/mod-item-recovery/src/ExactItemRecovery.cpp'))).read_text()
a=source.index('    if (shared)\n',source.index('char const* Restore'))
b=source.index('\n}\n}',a)
body=source[a:b]
header=r'''
#include <cassert>
#include <cstdint>
#include <future>
#include <memory>
#include <string>
using int32=int32_t; using uint32=uint32_t;
struct Transaction { bool Valid=true; bool IsValid(){return Valid;} void Invalidate(){Valid=false;} };
using Tx=std::shared_ptr<Transaction>;
struct State { std::weak_ptr<Transaction> TransactionRef; };
struct Session { int Kicks=0; void KickPlayer(char const*){++Kicks;} };
struct Player {
 State state; Session session; bool Recovery=false, Pay=true, Save=true; int Calls=0; int64_t Delta=0;
 bool ModifyMoney(int32 amount){++Calls; if(!Pay)return false; Delta+=amount;return true;}
 void RequireWalletRecovery(){Recovery=true;} Session* GetSession(){return &session;}
 void SaveGoldToDB(Tx const& t){if(Save)state.TransactionRef=t;else t->Invalidate();}
 State* GetAccountWalletState(){return &state;}
};
struct Mail { int Discarded=0,Published=0; void DiscardItems(){++Discarded;} void PublishStagedMail(int,Player*){++Published;} };
bool Queue=true,Receipt=true,Committed=true;int Commits=0,Resolves=0;
namespace Area52::Wallet {
 enum class QueueResult{Queued,Rejected};
 QueueResult QueueCurrency(Player&,uint32 c,uint32 d,uint32 n){assert(c==0&&d==0&&n==0);return Queue?QueueResult::Queued:QueueResult::Rejected;}
 bool ResolvePending(Player& p,bool wait){assert(wait);++Resolves;if(!Receipt){p.RequireWalletRecovery();p.session.KickPlayer("test");}return Receipt;}
}
struct Database {struct Result{std::future<bool> m_future;};Result AsyncCommitTransaction(Tx const& t){assert(t->Valid);++Commits;std::promise<bool> p;p.set_value(Committed);return {p.get_future()};}} CharacterDatabase;
std::string Run(Player& value,Mail& draft,bool shared,uint32 price){Player* player=&value;auto trans=std::make_shared<Transaction>();int stagedValue=1;auto staged=&stagedValue;
'''
tests=r'''
}
void Reset(){Queue=Receipt=Committed=true;Commits=Resolves=0;}
int main(){
 {Reset();Player p;Mail m;assert(Run(p,m,true,700)=="OK");assert(p.Delta==-700&&p.Calls==1&&Commits==1&&Resolves==1&&m.Published==1&&!m.Discarded);}
 {Reset();Player p;Mail m;assert(Run(p,m,true,0)=="OK");assert(p.Delta==0&&Commits==1&&Resolves==1&&m.Published==1);}
 {Reset();Player p;Mail m;p.Pay=false;assert(Run(p,m,true,700)=="UNKNOWN");assert(p.Recovery&&p.session.Kicks==1&&!Commits&&!m.Published&&m.Discarded==1);}
 {Reset();Player p;Mail m;Queue=false;assert(Run(p,m,true,700)=="UNKNOWN");assert(p.Recovery&&!Commits&&p.Calls==1&&p.Delta==-700&&!m.Published);}
 {Reset();Player p;Mail m;p.Save=false;assert(Run(p,m,true,700)=="UNKNOWN");assert(p.Recovery&&!Commits&&!m.Published);}
 {Reset();Player p;Mail m;Committed=false;Receipt=false;assert(Run(p,m,true,700)=="UNKNOWN");assert(p.Recovery&&Commits==1&&Resolves==1&&p.Calls==1&&p.Delta==-700&&!m.Published&&m.Discarded==1);}
 {Reset();Player p;Mail m;Committed=false;assert(Run(p,m,true,700)=="OK");assert(Resolves==1&&Commits==1&&m.Published==1&&p.Calls==1);}
 {Reset();Player p;Mail m;assert(Run(p,m,false,700)=="OK");assert(p.Delta==-700&&p.Calls==1&&m.Published==1&&Resolves==0);}
 {Reset();Player p;Mail m;Committed=false;assert(Run(p,m,false,700)=="UNKNOWN");assert(p.Delta==0&&p.Calls==2&&!m.Published&&m.Discarded==1&&Resolves==0);}
}
'''
with tempfile.TemporaryDirectory(prefix='wallet-recovery-adapter-') as directory:
 p=Path(directory);(p/'test.cpp').write_text(header+body+tests)
 subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS 9 actual recovery-payment branch groups; DB/mail/Player boundaries adapted; native fixture still required')
