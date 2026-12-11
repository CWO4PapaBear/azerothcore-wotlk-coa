from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('''#pragma once
#include <memory>
class CharacterDatabaseConnection;
template<class T>struct Transaction {bool valid=true;void Invalidate(){valid=false;}bool IsValid()const{return valid;}};
using CharacterDatabaseTransaction = std::shared_ptr<Transaction<CharacterDatabaseConnection>>;
''')
    (temp / 'DatabaseEnv.h').write_text('''#pragma once
#include "DatabaseEnvFwd.h"
#include <array>
#include <cstdint>
#include <deque>
#include <future>
#include <memory>
#include <string>
#include <vector>
enum { CHAR_SEL_A52_WALLET_MIGRATION_SYNC, CHAR_SEL_A52_WALLET_BALANCES_SYNC,
CHAR_SEL_A52_WALLET_RECEIPT_SYNC };
struct Statement { int id; template<class T> void SetData(int, T const&) {} };
struct Field { std::uint64_t value; template<class T> T Get() { return T(value); } };
struct Rows {
    std::vector<std::array<Field,4>> data; unsigned index=0;
    Field* Fetch() { return data[index].data(); }
    bool NextRow() { return ++index<data.size(); }
};
using PreparedQueryResult = std::shared_ptr<Rows>;
struct Callback { std::future<bool> m_future; };
struct Database {
    std::deque<PreparedQueryResult> reads; std::vector<int> queries;
    int writes=0; bool acknowledged=true;
    Statement* GetPreparedStatement(int id) { return new Statement{id}; }
    PreparedQueryResult Query(Statement* stmt) {
        queries.push_back(stmt->id); delete stmt;
        if(reads.empty()) return {};
        auto next=reads.front(); reads.pop_front(); return next;
    }
    Callback AsyncCommitTransaction(CharacterDatabaseTransaction const&) {
        ++writes; std::promise<bool> promise; promise.set_value(acknowledged);
        return {promise.get_future()};
    }
};
inline Database CharacterDatabase;
''')
    (temp / 'World.h').write_text('#pragma once\nstruct Realm {struct{unsigned Realm=52;}Id;}; inline Realm realm;\n')
    (temp / 'Realm.h').write_text('#pragma once\n#include "World.h"\n')
    (temp / 'QueryResult.h').write_text('#pragma once\n#include "DatabaseEnv.h"\n')
    (temp / 'CryptoRandom.h').write_text('''#pragma once
namespace Acore::Crypto {
template<class T> void GetRandomBytes(T& bytes) { unsigned i=0; for(auto& byte:bytes) byte=++i; }
}
''')
    (temp / 'main.cpp').write_text('''#include "Area52WalletSettlement.h"
#include "DatabaseEnv.h"
#include <cassert>
namespace Area52::Wallet { bool RuntimeReady(){return true;} bool RuntimeEnabled(){return true;} }
namespace Area52::Wallet {
bool BeforeExternalSettlement(std::uint32_t){return true;}
bool PrepareBoundReserve(Checkout&,ReserveRequest){return true;}
bool PrepareBoundReserveSequence(Checkout&,std::vector<ReserveStep>const&){return true;}
bool MatchBoundReserveReceipt(Checkout const&){return true;}
std::vector<unsigned> appended;
bool AppendCheckout(CharacterDatabaseTransaction const&, Checkout const& checkout) {
 appended.push_back(checkout.Account); return true;
}
bool ValidOperationId(std::string_view operation) {
 return operation.size()==32 && operation.find_first_not_of("0123456789abcdef")==std::string_view::npos;
}
}
auto rows(std::initializer_list<std::array<Field,4>> values) {
 return std::make_shared<Rows>(Rows{values});
}
int main() {
 using namespace Area52::Wallet;
 auto& db=CharacterDatabase;
 Checkout checkout; checkout.Operation="unchanged";
 assert(PrepareSettlement(52,7,{{383080,0,1}},checkout)==CheckoutResult::Rejected);
 assert(PrepareSettlement(52,7,{{0,0,1}},checkout)==CheckoutResult::Unavailable);
 db.reads={rows({{{{0},{0},{0},{0}}}})};
 assert(PrepareSettlement(52,7,{{0,0,1}},checkout)==CheckoutResult::Legacy);
 assert(checkout.Operation=="unchanged");
 db.reads={rows({{{{1},{0},{0},{0}}}}), rows({{{{1},{0},{0},{0}}},{{{0},{0},{100},{2}}}})};
 assert(PrepareSettlement(52,7,{{0,25,0},{975001,0,10}},checkout)==CheckoutResult::Ready);
 assert(checkout.Plan.Rows.size()==2 && checkout.Plan.Rows[0].After.Value==75);
 assert(checkout.Plan.Rows[1].After.Value==10);
 assert(checkout.Operation=="0102030405060708090a0b0c0d0e0f10");
 auto receipt=rows({{{{1},{0},{0},{0}}},{{{0},{0},{25},{0}}},{{{0},{975001},{0},{10}}}});
 db.reads={receipt}; db.acknowledged=false;
 assert(CommitSettlement(std::make_shared<Transaction<CharacterDatabaseConnection>>(),checkout)==SettlementResult::Committed);
 assert(db.writes==1);
 db.reads={rows({{{{1},{0},{0},{0}}}})};
 assert(CommitSettlement(std::make_shared<Transaction<CharacterDatabaseConnection>>(),checkout)==SettlementResult::Rejected);
 assert(db.writes==2);
 db.acknowledged=true; db.reads={rows({{{{1},{0},{0},{0}}}})};
 assert(CommitSettlement(std::make_shared<Transaction<CharacterDatabaseConnection>>(),checkout)==SettlementResult::Unresolved);
 db.reads={};
 assert(CommitSettlement(std::make_shared<Transaction<CharacterDatabaseConnection>>(),checkout)==SettlementResult::Unresolved);
 db.reads={rows({{{{0},{0},{26},{0}}},{{{0},{975001},{0},{10}}}})};
 assert(CommitSettlement(std::make_shared<Transaction<CharacterDatabaseConnection>>(),checkout)==SettlementResult::Unresolved);
 assert(db.writes==5);
 assert(CommitSettlement({},checkout)==SettlementResult::Rejected && db.writes==5);
 db.reads={rows({{{{1},{0},{0},{0}}}}), rows({{{{0},{0},{MaximumBalance},{2}}}})};
 assert(PrepareSettlement(52,7,{{0,0,1}},checkout)==CheckoutResult::Rejected);
 db.reads={rows({{{{1},{0},{0},{0}}}}), rows({{{{0},{0},{0},{2}}}})};
 assert(PrepareSettlement(52,7,{{0,1,0}},checkout)==CheckoutResult::Rejected);
 auto first=checkout; auto second=checkout; second.Account=8;
 auto transaction=std::make_shared<Transaction<CharacterDatabaseConnection>>();
 assert(!AppendSettlements(transaction,{first,first}) && appended.empty() && !transaction->IsValid());
 transaction=std::make_shared<Transaction<CharacterDatabaseConnection>>();
 auto foreign=second; foreign.Realm=53;
 assert(!AppendSettlements(transaction,{first,foreign}) && appended.empty() && !transaction->IsValid());
 transaction=std::make_shared<Transaction<CharacterDatabaseConnection>>();
 auto invalid=second; invalid.Plan.Rows[0].After.Value++;
 assert(!AppendSettlements(transaction,{first,invalid}) && appended.empty() && !transaction->IsValid());
 transaction=std::make_shared<Transaction<CharacterDatabaseConnection>>();
 assert(AppendSettlements(transaction,{second,first}));
 assert(appended==std::vector<unsigned>({7,8}));
 auto exact=[](){return rows({{{{0},{0},{25},{0}}},{{{0},{975001},{0},{10}}}});};
 auto absent=[](){return rows({{{{1},{0},{0},{0}}}});};
 db.acknowledged=false; db.reads={exact(),exact()};
 int before=db.writes;
 assert(CommitSettlements(transaction,{first,second})==SettlementResult::Committed && db.writes==before+1);
 db.reads={absent(),absent()};
 assert(CommitSettlements(transaction,{first,second})==SettlementResult::Rejected);
 db.reads={exact(),absent()};
 assert(CommitSettlements(transaction,{first,second})==SettlementResult::Unresolved);
 db.reads={exact(),{}};
 assert(CommitSettlements(transaction,{first,second})==SettlementResult::Unresolved);
 before=db.writes;
 assert(CommitSettlements(transaction,{first,first})==SettlementResult::Rejected && db.writes==before);
}
''')
    binary = temp / 'test'
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-I', str(temp), '-I', str(root / 'src/server/coa'), str(temp / 'main.cpp'),
                    str(root / 'src/server/coa/Area52WalletSettlement.cpp'), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('PASS native settlement: mixed debit/credit, exact receipt recovery, no write retries, overflow and failed reads')

print('Runtime mode is an explicit caller boundary fixture here; actual startup/reload behavior is qualified separately by area52_account_wallet_runtime.')
