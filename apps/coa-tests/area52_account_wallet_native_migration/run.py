from pathlib import Path
import json
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
task = Path('/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/realm-account-wallet-20261210')
import re
ids = sorted(set(re.findall(r'CHAR_[A-Z0-9_]+', (root/'src/server/coa/Area52WalletMigration.cpp').read_text())))
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('''#pragma once
#include <memory>
struct Transaction;
using CharacterDatabaseTransaction = std::shared_ptr<Transaction>;
''')
    (temp / 'DatabaseEnv.h').write_text('''#pragma once
#include "DatabaseEnvFwd.h"
#include <cstdint>
#include <functional>
#include <deque>
#include <map>
#include <string>
#include <variant>
#include <vector>
enum CharacterDatabaseStatements { ''' + ','.join(ids) + ''' };
struct Statement {
    CharacterDatabaseStatements id;
    std::map<int,std::variant<std::uint64_t,std::string>> values;
    template<class T> void SetData(int i,T value) { values[i]=std::uint64_t(value); }
    void SetData(int i,std::string const& value) { values[i]=value; }
};
struct Transaction {
    std::vector<std::unique_ptr<Statement>> statements;
    void Append(Statement* s) { statements.emplace_back(s); }
};
struct Field {
    std::variant<std::uint64_t,std::string> value;
    Field(std::uint64_t v):value(v){}
    Field(std::string v):value(v){}
    template<class T> T Get() const {
        if constexpr(std::is_same_v<T,std::string>) return std::get<std::string>(value);
        else return static_cast<T>(std::get<std::uint64_t>(value));
    }
};
struct Rows {
    std::vector<std::vector<Field>> rows;
    std::size_t index=0;
    Field* Fetch() { return rows[index].data(); }
    bool NextRow() { return ++index < rows.size(); }
};
using PreparedQueryResult=std::shared_ptr<Rows>;
inline std::deque<std::function<void()>> pending;
struct Query {
    PreparedQueryResult rows;
    template<class F> auto WithPreparedCallback(F f) { return [f,r=rows]{f(r);}; }
};
struct Future {
    bool success;
    template<class F> void AfterComplete(F f) { pending.push_back([f,s=success]{f(s);}); }
};
struct Database {
    std::deque<PreparedQueryResult> results;
    std::vector<std::unique_ptr<Statement>> queries;
    CharacterDatabaseTransaction committed;
    bool commitResult=true;
    Statement* GetPreparedStatement(CharacterDatabaseStatements id) { return new Statement{id,{}}; }
    Query AsyncQuery(Statement* statement) {
        queries.emplace_back(statement); if(results.empty()) throw 1;
        auto r=results.front(); results.pop_front(); return {r};
    }
    CharacterDatabaseTransaction BeginTransaction() { return std::make_shared<Transaction>(); }
    Future AsyncCommitTransaction(CharacterDatabaseTransaction const& tx) { committed=tx; return {commitResult}; }
};
inline Database CharacterDatabase;
''')
    (temp / 'WorldSession.h').write_text('''#pragma once
#include "DatabaseEnv.h"
struct Processor { template<class F> void AddCallback(F f) { pending.push_back(f); } };
class WorldSession {
public:
    std::uint32_t account=7;
    void* player=nullptr;
    Processor processor;
    std::uint32_t GetAccountId() const { return account; }
    void* GetPlayer() const { return player; }
    Processor& GetQueryProcessor() { return processor; }
    Future AddTransactionCallback(Future f) { return f; }
};
''')
    (temp / 'ObjectMgr.h').write_text('''#pragma once
#include <cstdint>
struct ItemTemplate { bool IsCurrencyToken() const { return true; } };
struct ObjectMgr {
    ItemTemplate item;
    ItemTemplate const* GetItemTemplate(std::uint32_t id) { return id==975001 || id==383080 ? &item : nullptr; }
};
inline ObjectMgr manager;
inline ObjectMgr* sObjectMgr=&manager;
''')
    (temp / 'QueryResult.h').write_text('#pragma once\n#include "DatabaseEnv.h"\n')
    (temp / 'main.cpp').write_text('''#include "Area52WalletMigration.h"
#include "Area52WalletDatabase.h"
#include "WorldSession.h"
#include <cassert>
using namespace Area52::Wallet;
std::optional<BalanceSnapshot> balances=BalanceSnapshot{};
int balanceReads=0,credits=0;
namespace Area52::Wallet { bool RuntimeReady(){return true;} bool RuntimeEnabled(){return true;} }
namespace Area52::Wallet {
bool CurrencyCatalogReady() { return true; }
bool IsSharedItemCurrency(std::uint32_t id) { return id==975001; }
void LoadBalances(WorldSession&,std::uint32_t realm,LoadCallback cb) {
    assert(realm==52); ++balanceReads; pending.push_back([cb]{cb(balances);});
}
bool AppendOperation(CharacterDatabaseTransaction const& tx,std::uint32_t realm,std::uint32_t account,
    std::string const& id,OperationPlan const& plan,std::uint64_t) {
    assert(tx && realm==52 && account==7 && id=="a5200000000000000000000000000001");
    assert(plan.Rows.size()==2 && plan.Rows[0].Change.Currency==0 && plan.Rows[0].After.Value==100);
    assert(plan.Rows[1].Change.Currency==975001 && plan.Rows[1].After.Value==50); ++credits; return true;
}
}
PreparedQueryResult rows(std::vector<std::vector<Field>> values) { return std::make_shared<Rows>(Rows{values,0}); }
int main() {
    WorldSession session;
    auto run=[&](bool expected) {
        int calls=0; PrepareFirstLogin(session,52,[&](bool value){ ++calls; assert(value==expected); });
        while(!pending.empty()) { auto next=std::move(pending.front()); pending.pop_front(); next(); }
        assert(calls==1 && CharacterDatabase.results.empty());
    };
    CharacterDatabase.results={nullptr}; run(false);
    assert(balanceReads==0 && !CharacterDatabase.committed);
    CharacterDatabase.results={rows({{1}})}; run(true);
    assert(balanceReads==0 && !CharacterDatabase.committed);
    balances=std::nullopt; CharacterDatabase.results={rows({{0}})}; run(false);
    assert(balanceReads==1 && !CharacterDatabase.committed);
    balances=BalanceSnapshot{};
    CharacterDatabase.results={rows({{0}}),rows({{1,0,0,0,0,0,std::string("")}}),rows({{1}})};
    run(true); assert(CharacterDatabase.committed->statements.size()==2 && credits==0);
    CharacterDatabase.results={rows({{0}}),rows({
        {1,0,0,0,0,0,std::string("")}, {0,0,1,1,0,100,std::string("100")},
        {0,1,100,1,975001,50,std::string("snapshot")}, {0,1,101,1,383080,5,std::string("essence")}}),rows({{1}})};
    run(true); assert(credits==1 && CharacterDatabase.committed->statements.size()==6);
    auto& imported=*CharacterDatabase.committed->statements[1];
    assert(imported.id==CHAR_INS_A52_BOUND_RESERVE_IMPORT && imported.values.size()==3);
    assert(std::get<std::uint64_t>(imported.values.at(0))==52 && std::get<std::uint64_t>(imported.values.at(1))==7 && std::get<std::uint64_t>(imported.values.at(2))==7);
    auto& journal=*CharacterDatabase.committed->statements[4];
    assert(journal.id==CHAR_INS_A52_WALLET_ITEM_SOURCE && journal.values.size()==15);
    assert(std::get<std::uint64_t>(journal.values.at(3))==7);
    assert(std::get<std::uint64_t>(journal.values.at(9))==50);
    assert(std::get<std::string>(journal.values.at(14))=="snapshot");
    CharacterDatabase.results={rows({{0}}),rows({{1,0,0,0,0,0,std::string("")}}),nullptr};
    run(false);
    auto reads=CharacterDatabase.queries.size(); session.player=&session; run(false);
    assert(CharacterDatabase.queries.size()==reads);
}
''')
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-fno-sanitize-recover=all', '-I', str(temp), '-I', str(root / 'src/server/coa'),
                    str(root / 'src/server/coa/Area52WalletMigration.cpp'), str(temp / 'main.cpp'),
                    '-o', str(temp / 'check')], check=True)
    subprocess.run([str(temp / 'check')], check=True)
print('PASS native migration coordinator: failed-read rejection, completed-account skip, guarded bindings, Essence exclusion and postcommit readback')

print('Runtime mode is an explicit caller boundary fixture here; actual startup/reload behavior is qualified separately by area52_account_wallet_runtime.')
