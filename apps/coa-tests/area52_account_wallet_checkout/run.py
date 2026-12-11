from pathlib import Path
import ast
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('''#pragma once
#include <memory>
struct Transaction {bool valid=true;void Invalidate(){valid=false;}bool IsValid()const{return valid;}};
using CharacterDatabaseTransaction = std::shared_ptr<Transaction>;
''')
    (temp / 'DatabaseEnv.h').write_text('''#pragma once
#include <cstdint>
#include <memory>
#include <vector>
struct Field { std::uint64_t value; template<class T> T Get() { return T(value); } };
struct Rows { Field fields[3]; Field* Fetch() { return fields; } };
struct Database {
    std::shared_ptr<Rows> next;
    std::vector<std::uint32_t> arguments;
    template<class... T> auto Query(char const*, T... args) { arguments={args...}; return next; }
};
inline Database CharacterDatabase;
''')
    (temp / 'QueryResult.h').write_text('#pragma once\n#include "DatabaseEnv.h"\n')
    (temp / 'CryptoRandom.h').write_text('''#pragma once
namespace Acore::Crypto {
template<class T> void GetRandomBytes(T& bytes) { unsigned i=0; for(auto& byte:bytes) byte=++i; }
}
''')
    (temp / 'main.cpp').write_text('''#include "Area52WalletCheckout.h"
#include "DatabaseEnv.h"
#include <cassert>
namespace Area52::Wallet {
bool reserveAppend=true,operationAppend=true;
bool AppendBoundReserve(CharacterDatabaseTransaction const&,Checkout const&){return reserveAppend;}
CheckoutResult PrepareSettlement(std::uint32_t realm,std::uint32_t account,std::vector<Mutation>const& changes,Checkout& out,ReserveRequest){
 if(!realm || !account || changes.size()!=1 || IsCharacterSpecific(changes[0].Currency))return CheckoutResult::Rejected;
 auto currency=changes[0].Currency;
 auto rows=CharacterDatabase.Query("fixture",realm,account,realm,account,currency,realm,account,currency);
 if(!rows)return CheckoutResult::Unavailable;
 if(!rows->fields[0].value)return CheckoutResult::Legacy;
 Checkout candidate;candidate.Realm=realm;candidate.Account=account;candidate.Operation="0102030405060708090a0b0c0d0e0f10";
 if(PlanOperation({{currency,{rows->fields[1].value,rows->fields[2].value}}},changes,{},candidate.Plan)!=OperationResult::Ready)return CheckoutResult::Rejected;
 out=candidate;return CheckoutResult::Ready;
}
bool AppendOperation(CharacterDatabaseTransaction const& tx, std::uint32_t realm, std::uint32_t account,
    std::string const& operation, OperationPlan const& plan, std::uint64_t timestamp) {
    return operationAppend && tx && realm==52 && account==7 && operation=="0102030405060708090a0b0c0d0e0f10" &&
        plan.Rows.size()==1 && plan.Rows[0].Change.Debit==25 && timestamp>0;
}
}
int main() {
    using namespace Area52::Wallet;
    Checkout result; result.Operation="unchanged";
    assert(PrepareCheckout(0,7,975001,25,result)==CheckoutResult::Rejected);
    assert(PrepareCheckout(52,7,383080,25,result)==CheckoutResult::Rejected);
    assert(PrepareCheckout(52,7,975001,25,result)==CheckoutResult::Unavailable);
    assert(result.Operation=="unchanged");
    CharacterDatabase.next=std::make_shared<Rows>(Rows{{{0},{100},{0}}});
    assert(PrepareCheckout(52,7,975001,25,result)==CheckoutResult::Legacy);
    assert((CharacterDatabase.arguments==std::vector<std::uint32_t>{52,7,52,7,975001,52,7,975001}));
    CharacterDatabase.next->fields[0].value=1;
    CharacterDatabase.next->fields[1].value=24;
    assert(PrepareCheckout(52,7,975001,25,result)==CheckoutResult::Rejected);
    assert(result.Operation=="unchanged");
    CharacterDatabase.next->fields[1].value=MaximumBalance;
    assert(PrepareCheckout(52,7,975001,25,result)==CheckoutResult::Ready);
    assert(result.Plan.Rows[0].After.Value==MaximumBalance-25);
    assert(AppendCheckout(std::make_shared<Transaction>(),result));
    assert(!AppendCheckout({},result));
    auto failed=std::make_shared<Transaction>();reserveAppend=false;
    assert(!AppendCheckout(failed,result)&&!failed->IsValid());reserveAppend=true;
    failed=std::make_shared<Transaction>();operationAppend=false;
    assert(!AppendCheckout(failed,result)&&!failed->IsValid());operationAppend=true;
    CharacterDatabase.next->fields[2].value=MaximumBalance;
    assert(PrepareCheckout(52,7,975001,25,result)==CheckoutResult::Rejected);
}
''')
    binary = temp / 'test'
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-I', str(temp), '-I', str(root / 'src/server/coa'), str(temp / 'main.cpp'),
                    str(root / 'src/server/coa/Area52WalletCheckout.cpp'), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('PASS native checkout: legacy/shared isolation, failed reads, insufficient funds, uint64, transaction adapter')

tree = ast.parse((root / 'apps/coa-tests/combined_purchase_payment/run.py').read_text())
stub = next(ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == 'stub' for target in node.targets))
header = '\n'.join(line for line in (root / 'src/server/coa/Area52VanityPurchase.h').read_text().splitlines()
                   if not line.startswith('#include'))
stub = stub.replace('struct Session{', 'struct Session{bool kicked=false; void KickPlayer(char const*){kicked=true;}')
stub = stub.replace(' Player(){', ' bool recovery=false; bool RequiresWalletRecovery()const{return recovery;} void RequireWalletRecovery(){recovery=true;}\n Player(){')
wallet = r'''
struct Realm { struct {uint32 Realm=52;} Id; } realm;
namespace Area52::Wallet {
enum class CheckoutResult {Legacy,Ready,Rejected,Unavailable};
struct Checkout {};
struct Mutation {uint32 currency; uint64_t debit,credit;};
enum class SettlementResult {Committed,Rejected,Unresolved};
inline bool unresolved=false,recovered=false;
inline CheckoutResult mode=CheckoutResult::Legacy;
inline bool append=true;
inline unsigned notices=0;
CheckoutResult PrepareSettlement(uint32 r,uint32 account,std::vector<Mutation> const&,Checkout&) {
    assert(r==52&&account==9); return mode;
}
SettlementResult CommitSettlement(CharacterDatabaseTransaction const& tx,Checkout const&) {
    bool ok=CharacterDatabase.AsyncCommitTransaction(tx).m_future.get();
    if(unresolved)return SettlementResult::Unresolved;
    if(recovered){CharacterDatabase.committed=true;return SettlementResult::Committed;}
    return ok?SettlementResult::Committed:SettlementResult::Rejected;
}
bool AppendCheckout(CharacterDatabaseTransaction const& tx,Checkout const&) {
    if(append) tx->Append("WALLET DEBIT"); return append;
}
void NotifyWalletChanged(Session&) {assert(CharacterDatabase.committed);++notices;}
}
'''
tests = r'''
void reset() {CharacterDatabase=Database{};Area52::Wallet::notices=0;Area52::Wallet::append=true;
Area52::Wallet::unresolved=false;Area52::Wallet::recovered=false;}
int main() {
    using namespace Area52::Wallet;
    {reset();mode=CheckoutResult::Legacy;Player p;Item token{975001,100,1};p.items[0xff17]=&token;
     assert(Area52Vanity::Purchase(&p,42,25,false));assert(p.charged==25&&notices==0);}
    for(auto currency:{975001u,375250u,97751u,1297306u}) {
     reset();mode=CheckoutResult::Ready;Player p;Item token{currency,100,1};p.items[0xff17]=&token;
     assert(Area52Vanity::Purchase(&p,42,25,false,currency));
     assert(p.charged==0&&token.count==100&&notices==1);
     assert(CharacterDatabase.history.back()->statements.front()=="WALLET DEBIT");
     for(auto const& sql:CharacterDatabase.history.back()->statements)
       assert(sql.find("count=count-")==std::string::npos);
    }
    {reset();mode=CheckoutResult::Ready;Player p;
     assert(Area52Vanity::Purchase(&p,42,25,true));assert(p.notified&&p.delivered&&notices==1);
     delete p.delivered;}
    for(int failure:{1,2}) {
     reset();mode=CheckoutResult::Ready;CharacterDatabase.fail=failure;Player p;
     assert(!Area52Vanity::Purchase(&p,42,25,true));assert(!p.notified&&!p.delivered&&!notices);
    }
    for(auto rejected:{CheckoutResult::Rejected,CheckoutResult::Unavailable}) {
     reset();mode=rejected;Player p;Item token{975001,100,1};p.items[0xff17]=&token;
     assert(!Area52Vanity::Purchase(&p,42,25,false));assert(!CharacterDatabase.calls&&!p.charged);
    }
    {reset();mode=CheckoutResult::Ready;append=false;Player p;
     assert(!Area52Vanity::Purchase(&p,42,25,false));assert(CharacterDatabase.calls==1&&!notices);}
    {reset();mode=CheckoutResult::Ready;Player p;p.full=true;
     assert(!Area52Vanity::Purchase(&p,42,25,true));assert(!CharacterDatabase.calls&&!notices);}
    {reset();mode=CheckoutResult::Ready;unresolved=true;Player p;
     assert(!Area52Vanity::Purchase(&p,42,25,true));assert(p.recovery&&p.session.kicked&&!p.delivered&&!notices);
     auto calls=CharacterDatabase.calls;assert(!Area52Vanity::Purchase(&p,42,25,true));assert(calls==CharacterDatabase.calls);}
    {reset();mode=CheckoutResult::Ready;recovered=true;CharacterDatabase.fail=2;Player p;
     assert(Area52Vanity::Purchase(&p,42,25,true));assert(p.delivered&&notices==1&&!p.recovery);
     assert(CharacterDatabase.calls==2);delete p.delivered;}
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(stub + wallet + header + tests)
    subprocess.run(['c++', '-std=c++20', '-fsanitize=undefined', '-DFMT_HEADER_ONLY',
                    '-I' + str(root / 'deps/fmt/include'), str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS actual Vanity purchase: shared debit and delivery in one transaction, no physical double charge, failures')

