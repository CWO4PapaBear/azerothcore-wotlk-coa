from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = '\n'.join(line for line in (root / 'src/server/coa/Area52WalletMail.cpp').read_text().splitlines()
                   if not line.startswith('#include'))
stub = r'''
#include <cassert>
#include <cstdint>
#include <limits>
#include <memory>
#include <string>
#include <vector>
#include "Area52WalletMail.h"
#include "Area52WalletOperation.h"
enum {CHAR_UPD_A52_WALLET_MAIL_MONEY,CHAR_INS_A52_WALLET_MAIL_MONEY_GUARD,MAIL_STATE_CHANGED,
CONFIG_TRIAL_MONEY_CAP};
struct Statement {int id; std::vector<std::uint64_t> args;
 void SetData(unsigned index,std::uint64_t value){if(args.size()<=index)args.resize(index+1);args[index]=value;}};
struct Transaction {std::vector<std::string> sql; std::vector<Statement> prepared;
 void Append(char const* value){sql.emplace_back(value);}
 void Append(Statement* value){prepared.push_back(*value);delete value;}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Database {int begun=0; CharacterDatabaseTransaction last;
 auto BeginTransaction(){++begun;return last=std::make_shared<Transaction>();}
 auto GetPreparedStatement(int id){return new Statement{id,{}};}} CharacterDatabase;
struct Session {bool bot=false,trial=false,kicked=false; bool IsBot(){return bot;}
 bool IsTrialAccount(){return trial;} unsigned GetAccountId(){return 7;}
 void KickPlayer(char const*){kicked=true;}};
struct Guid {unsigned GetCounter()const{return 9;}};
struct Player {Session session;bool recovery=false,m_mailsUpdated=false;
 auto GetSession(){return &session;} auto GetGUID(){return Guid{};}
 bool RequiresWalletRecovery()const{return recovery;} void RequireWalletRecovery(){recovery=true;}};
struct Mail {unsigned money=10,receiver=9,messageID=123,state=0;};
struct Realm {struct {unsigned Realm=52;}Id;}realm;
namespace AscensionFreePick {inline bool enabled=true; bool Applies(Player*){return enabled;}}
struct World {unsigned cap=0; unsigned getIntConfig(int){return cap;}}world;
auto* sWorld=&world;
struct Scripts {int calls=0;int change=0; void OnPlayerMoneyChanged(Player*,std::int32_t& amount){++calls;amount+=change;}}scripts;
auto* sScriptMgr=&scripts;
namespace Area52::Wallet {
enum class CheckoutResult{Legacy,Ready,Rejected,Unavailable};
enum class SettlementResult{Committed,Rejected,Unresolved};
struct Checkout {std::string Operation="id";OperationPlan Plan;};
inline CheckoutResult mode=CheckoutResult::Ready;
inline SettlementResult result=SettlementResult::Committed;
inline unsigned notices=0,commits=0;
CheckoutResult PrepareSettlement(unsigned r,unsigned a,std::vector<Mutation> changes,Checkout& output){
 assert(r==52&&a==7&&changes.size()==1&&changes[0].Currency==0);
 output.Plan.Rows={PlannedRow{changes[0],{100,1},{100+changes[0].Credit,2}}};return mode;}
bool AppendCheckout(CharacterDatabaseTransaction const& tx,Checkout const&){tx->Append("WALLET");return true;}
SettlementResult CommitSettlement(CharacterDatabaseTransaction const&,Checkout const&){++commits;return result;}
void NotifyWalletChanged(Session&){++notices;}
}
'''
tests = r'''
void reset(){CharacterDatabase=Database{};scripts=Scripts{};world=World{};
 Area52::Wallet::mode=Area52::Wallet::CheckoutResult::Ready;
 Area52::Wallet::result=Area52::Wallet::SettlementResult::Committed;
 Area52::Wallet::notices=Area52::Wallet::commits=0;AscensionFreePick::enabled=true;}
int main(){using namespace Area52::Wallet;
 {reset();Player p;Mail m;assert(ClaimMailMoney(p,m)==MailClaimResult::Committed);
  assert(m.money==0&&m.state==MAIL_STATE_CHANGED&&p.m_mailsUpdated&&notices==1&&commits==1);
  auto tx=CharacterDatabase.last;assert(tx->prepared.size()==1);
  assert(tx->prepared[0].args==std::vector<std::uint64_t>({123,9,10}));
  assert(tx->sql[2]=="INSERT INTO area52_wallet_mail_guard VALUES(IF(ROW_COUNT()=1,1,0))");
  assert(scripts.calls==1);assert(ClaimMailMoney(p,m)==MailClaimResult::Legacy&&commits==1);}
 for(auto failed:{SettlementResult::Rejected,SettlementResult::Unresolved}){
  reset();result=failed;Player p;Mail m;assert(ClaimMailMoney(p,m)==MailClaimResult::Rejected);
  assert(m.money==10&&!p.m_mailsUpdated&&!notices);
  assert(p.recovery==(failed==SettlementResult::Unresolved));assert(p.session.kicked==p.recovery);}
 for(auto state:{CheckoutResult::Legacy,CheckoutResult::Unavailable,CheckoutResult::Rejected}){
  reset();mode=state;Player p;Mail m;assert(ClaimMailMoney(p,m)==
   (state==CheckoutResult::Legacy?MailClaimResult::Legacy:MailClaimResult::Rejected));
  assert(!CharacterDatabase.begun&&!scripts.calls&&m.money==10);}
 {reset();Player p;Mail m;m.receiver=8;assert(ClaimMailMoney(p,m)==MailClaimResult::Rejected);assert(!commits);}
 {reset();Player p;Mail m;p.session.bot=true;assert(ClaimMailMoney(p,m)==MailClaimResult::Legacy);assert(!commits);}
 {reset();Player p;Mail m;AscensionFreePick::enabled=false;assert(ClaimMailMoney(p,m)==MailClaimResult::Legacy);}
 {reset();Player p;Mail m;p.session.trial=true;world.cap=105;assert(ClaimMailMoney(p,m)==MailClaimResult::Rejected);assert(!commits);}
 {reset();Player p;Mail m;scripts.change=-10;assert(ClaimMailMoney(p,m)==MailClaimResult::Rejected);assert(!commits);}
 {reset();Player p;Mail m;p.recovery=true;assert(ClaimMailMoney(p,m)==MailClaimResult::Rejected);assert(!commits);}
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(stub + source + tests)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-I', str(root / 'src/server/coa'), str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
native = (root / 'src/server/game/Handlers/MailHandler.cpp').read_text()
claim = native[native.index('void WorldSession::HandleMailTakeMoney'):native.index('void WorldSession::HandleGetMailList')]
assert claim.index('CanOpenMailBox') < claim.index('ClaimMailMoney') < claim.index('ModifyMoney')
print('PASS native mail claim: ownership, transaction delivery, receipt outcomes, earning hook, cap, realm/bot isolation')
