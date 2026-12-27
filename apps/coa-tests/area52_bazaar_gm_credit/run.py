from pathlib import Path
import subprocess,tempfile

root=Path(__file__).resolve().parents[3]
source=(root/'src/server/scripts/Commands/cs_modify.cpp').read_text()
start=source.index('    static bool HandleModifyBazaarTokensCommand(')
end=source.index('\n    }',start)+6
handler=source[start:end]
assert '{ "bazaartokens", HandleModifyBazaarTokensCommand, SEC_GAMEMASTER, Console::Yes }' in source
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 code=r'''
#include "Area52WalletAmount.h"
#include <cassert>
#include <vector>
#include <memory>
using uint32=unsigned;
constexpr unsigned SEC_GAMEMASTER=3;
struct Session { unsigned security=3,account=7; unsigned GetSecurity(){return security;} unsigned GetAccountId(){return account;} };
struct PlayerIdentifier { void* GetConnectedPlayer(){return nullptr;} unsigned GetGUID(){return 19;} std::string GetName(){return "OfflineAlt";} };
struct ChatHandler { Session* session; bool lower=false; int messages=0; Session* GetSession(){return session;} bool HasLowerSecurity(void*,unsigned){return lower;} template<class...T> void SendSysMessage(T...){++messages;} template<class...T> void PSendSysMessage(T...){++messages;} };
struct Cache { unsigned account=42; unsigned GetCharacterAccountIdByGuid(unsigned){return account;} } cache,*sCharacterCache=&cache;
struct Sessions { Session recipient; unsigned requested=0; bool online=true; Session* FindSession(unsigned account){requested=account;return online?&recipient:nullptr;} } sessions,*sWorldSessionMgr=&sessions;
struct { struct { unsigned Realm=52; } Id; } realm;
struct Database { int begun=0; int BeginTransaction(){return ++begun;} } CharacterDatabase;
int audits=0,notices=0,prepares=0,commits=0; bool append=true;
#define LOG_INFO(...) ++audits
namespace Area52::Wallet {
constexpr unsigned BazaarToken=975001;
enum class CheckoutResult { Ready,Rejected,Unavailable,Legacy };
enum class SettlementResult { Committed,Rejected,Unresolved };
struct Mutation { unsigned currency; Amount debit,credit; };
struct Checkout { std::string Operation="0123456789abcdef0123456789abcdef"; };
CheckoutResult ready=CheckoutResult::Ready;
SettlementResult result=SettlementResult::Committed;
Amount balance=10,credit=0;
CheckoutResult PrepareSettlement(unsigned r,unsigned a,std::vector<Mutation> v,Checkout&) {
 ++prepares; assert(r==52&&a==42&&v.size()==1&&v[0].currency==975001&&v[0].debit==0);
 credit=v[0].credit; Amount next; if(Apply(balance,0,credit,next)!=Result::Success)return CheckoutResult::Rejected;return ready;
}
bool AppendCheckout(int,Checkout const&){return append;}
SettlementResult CommitSettlement(int,Checkout const&){++commits;if(result==SettlementResult::Committed)balance+=credit;return result;}
void NotifyWalletChanged(Session&){++notices;}
}
'''+handler+r'''
int main(){
 using namespace Area52::Wallet;
 Session actor; ChatHandler h{&actor}; PlayerIdentifier target;
 actor.security=0;assert(!HandleModifyBazaarTokensCommand(&h,target,"10")&&prepares==0);
 actor.security=3;h.lower=true;assert(!HandleModifyBazaarTokensCommand(&h,target,"10")&&prepares==0);h.lower=false;
 for(auto s:{"0","-1","+1","1.5"," 1","01","18446744073709551616",""})assert(!HandleModifyBazaarTokensCommand(&h,target,s));
 assert(prepares==0);cache.account=0;assert(!HandleModifyBazaarTokensCommand(&h,target,"1"));cache.account=42;
 for(auto r:{CheckoutResult::Legacy,CheckoutResult::Unavailable,CheckoutResult::Rejected}) { ready=r;assert(!HandleModifyBazaarTokensCommand(&h,target,"1")&&balance==10&&commits==0); }
 ready=CheckoutResult::Ready;append=false;assert(!HandleModifyBazaarTokensCommand(&h,target,"1")&&commits==0);append=true;
 result=SettlementResult::Rejected;assert(!HandleModifyBazaarTokensCommand(&h,target,"1")&&balance==10&&notices==0);
 result=SettlementResult::Unresolved;assert(!HandleModifyBazaarTokensCommand(&h,target,"1")&&balance==10&&notices==0);
 result=SettlementResult::Committed;assert(HandleModifyBazaarTokensCommand(&h,target,"25")&&balance==35&&notices==1&&sessions.requested==42);
 sessions.online=false;h.session=nullptr;assert(HandleModifyBazaarTokensCommand(&h,target,"5")&&balance==40&&notices==1);
 balance=MaximumBalance;assert(!HandleModifyBazaarTokensCommand(&h,target,"1")&&balance==MaximumBalance);
 balance=0;assert(HandleModifyBazaarTokensCommand(&h,target,"18446744073709551615")&&balance==MaximumBalance);
 assert(audits==5&&commits==5);
}
'''
 (p/'test.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('Actual GM handler: permissions, parsing, offline account, overflow, commit outcomes and notification passed; DB/session boundaries adapted.')
