from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('''#pragma once
#include <memory>
struct MockTransaction;
using CharacterDatabaseTransaction = std::shared_ptr<MockTransaction>;
''')
    (temp / 'DatabaseEnv.h').write_text('''#pragma once
#include "DatabaseEnvFwd.h"
#include <cstdint>
#include <functional>
#include <map>
#include <string>
#include <variant>
#include <vector>
enum Id { CHAR_SEL_A52_WALLET_BALANCES, CHAR_SEL_A52_WALLET_RECEIPT,
    CHAR_INS_A52_WALLET_BALANCE, CHAR_INS_A52_WALLET_OPERATION, CHAR_UPD_A52_WALLET_BALANCE };
struct MockStatement {
    Id id;
    std::map<int, std::variant<std::uint64_t, std::string>> values;
    template<class T> void SetData(int i, T value) { values[i] = std::uint64_t(value); }
    void SetData(int i, std::string const& value) { values[i] = value; }
};
struct MockTransaction {
    std::vector<std::unique_ptr<MockStatement>> statements;
    void Append(MockStatement* value) { statements.emplace_back(value); }
};
struct Field {
    std::uint64_t value;
    template<class T> T Get() const { return static_cast<T>(value); }
};
struct Rows {
    std::vector<std::vector<Field>> values;
    std::size_t index = 0;
    Field* Fetch() { return values[index].data(); }
    bool NextRow() { return ++index < values.size(); }
};
using PreparedQueryResult = std::shared_ptr<Rows>;
struct Query {
    PreparedQueryResult result;
    template<class F> auto WithPreparedCallback(F callback) { return [callback, r=result]() { callback(r); }; }
};
struct Database {
    PreparedQueryResult next;
    std::unique_ptr<MockStatement> last;
    MockStatement* GetPreparedStatement(Id id) { return new MockStatement{id,{}}; }
    Query AsyncQuery(MockStatement* statement) { last.reset(statement); return {next}; }
};
inline Database CharacterDatabase;
''')
    (temp / 'QueryCallback.h').write_text('#pragma once\n')
    (temp / 'QueryResult.h').write_text('#pragma once\n#include "DatabaseEnv.h"\n')
    (temp / 'WorldSession.h').write_text('''#pragma once
#include "DatabaseEnv.h"
struct Processor { template<class F> void AddCallback(F callback) { callback(); } };
class WorldSession {
public:
    std::uint32_t account = 7;
    Processor processor;
    std::uint32_t GetAccountId() const { return account; }
    Processor& GetQueryProcessor() { return processor; }
};
''')
    (temp / 'main.cpp').write_text('''#include "Area52WalletDatabase.h"
#include "DatabaseEnv.h"
#include "WorldSession.h"
#include <cassert>
int main() {
    using namespace Area52::Wallet;
    OperationPlan plan;
    assert(PlanOperation({{975001,{100,4}}},{{975001,25,0}},{},plan)==OperationResult::Ready);
    auto transaction=std::make_shared<MockTransaction>();
    auto id=std::string(32,'a');
    assert(AppendOperation(transaction,52,7,id,plan,123));
    assert(transaction->statements.size()==3);
    auto& record=*transaction->statements[1];
    assert(record.id==CHAR_INS_A52_WALLET_OPERATION && record.values.size()==16);
    assert(std::get<std::uint64_t>(record.values.at(0))==52);
    assert(std::get<std::uint64_t>(record.values.at(1))==7);
    assert(std::get<std::string>(record.values.at(2))==id);
    assert(std::get<std::uint64_t>(record.values.at(3))==975001);
    for(int index:{4,6,12,13}) assert(std::get<std::uint64_t>(record.values.at(index))==25);
    for(int index:{5,7,14}) assert(std::get<std::uint64_t>(record.values.at(index))==0);
    assert(std::get<std::uint64_t>(record.values.at(11))==4);
    assert(std::get<std::uint64_t>(record.values.at(15))==123);
    plan.Rows[0].After.Value=999;
    assert(!AppendOperation(transaction,52,7,id,plan,123));
    assert(transaction->statements.size()==3);
    assert(!AppendOperation(transaction,52,0,id,plan,123));
    assert(!ValidOperationId("not-an-operation"));
    WorldSession session;
    bool called=false;
    LoadBalances(session,52,[&](auto result){ called=true; assert(!result); });
    assert(called);
    CharacterDatabase.next=std::make_shared<Rows>(Rows{{{{1},{0},{0},{0}}},0});
    LoadBalances(session,52,[](auto result){ assert(result && result->empty()); });
    CharacterDatabase.next->values.push_back({{0},{975001},{MaximumBalance},{5}});
    LoadBalances(session,52,[](auto result){ assert(result && result->at(975001).Value==MaximumBalance); });
    CharacterDatabase.next=std::make_shared<Rows>(Rows{{{{1},{0},{0},{0}},{{0},{975001},{25},{0}}},0});
    LoadReceipt(session,52,id,[](auto result){ assert(result && result->size()==1 && (*result)[0].Debit==25); });
    assert(std::get<std::uint64_t>(CharacterDatabase.last->values.at(1))==7);
}
''')
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-fno-sanitize-recover=all', '-I', str(temp), '-I', str(root / 'src/server/coa'),
                    str(root / 'src/server/coa/Area52WalletDatabase.cpp'), str(temp / 'main.cpp'),
                    '-o', str(temp / 'check')], check=True)
    subprocess.run([str(temp / 'check')], check=True)
print('PASS native adapter bindings, amount precision, owner scoping, rejected-plan isolation and failed-read distinction')
