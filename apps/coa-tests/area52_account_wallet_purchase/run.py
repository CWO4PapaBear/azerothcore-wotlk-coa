from pathlib import Path
import subprocess
import tempfile
import os

root = Path(__file__).resolve().parents[3]
stage = Path(os.environ.get('WALLET_BOUND_RESERVE_STAGE', root))
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('''#pragma once
#include <memory>
struct Transaction { int statements = 0; };
using CharacterDatabaseTransaction = std::shared_ptr<Transaction>;
''')
    (temp / 'DatabaseEnv.h').write_text('''#pragma once
#include "DatabaseEnvFwd.h"
#include <functional>
#include <deque>
inline std::deque<std::function<void()>> pending;
struct Future {
    bool result;
    template<class F> void AfterComplete(F f) { pending.push_back([f,r=result]{ f(r); }); }
};
struct Database {
    bool commitResult = true;
    int commits = 0;
    CharacterDatabaseTransaction BeginTransaction() { return std::make_shared<Transaction>(); }
    Future AsyncCommitTransaction(CharacterDatabaseTransaction const& tx) {
        ++commits; if (tx->statements != 3) throw 1; return {commitResult};
    }
};
inline Database CharacterDatabase;
''')
    (temp / 'WorldSession.h').write_text('''#pragma once
#include "DatabaseEnv.h"
#include <cstdint>
class WorldSession {
public:
    std::uint32_t GetAccountId() const { return 7; }
    Future AddTransactionCallback(Future value) { return value; }
};
''')
    (temp / 'main.cpp').write_text('''#include "Area52WalletPurchase.h"
#include "Area52WalletSettlement.h"
#include "Area52WalletBoundReserveDatabase.h"
#include "WorldSession.h"
#include <cassert>
using namespace Area52::Wallet;
std::deque<std::optional<std::vector<Mutation>>> receipts;
std::optional<BalanceSnapshot> balances;
bool append = true;
bool reserveReceipt = true;
namespace Area52::Wallet {
void NotifyWalletChanged(WorldSession&) { }
bool ValidOperationId(std::string_view id) { return id.size()==32; }
void LoadReceipt(WorldSession&,std::uint32_t realm,std::string const&,ReceiptCallback callback) {
    assert(realm==52 && !receipts.empty()); auto r=receipts.front(); receipts.pop_front();
    pending.push_back([callback,r]{callback(r);});
}
void LoadBalances(WorldSession&,std::uint32_t,LoadCallback callback) {
    pending.push_back([callback]{callback(balances);});
}
CheckoutResult PrepareSettlement(std::uint32_t realm,std::uint32_t account,
    std::vector<Mutation> const& changes,Checkout& out,ReserveRequest reserve) {
    assert(realm==52 && account==7 && reserve.BoundCredit==0);
    Checkout next;next.Realm=realm;next.Account=account;
    if(!balances || PlanOperation(*balances,changes,{},next.Plan)!=OperationResult::Ready)
        return CheckoutResult::Rejected;
    next.Reserve.Active=true;next.Reserve.Consumed=25;out=next;return CheckoutResult::Ready;
}
bool MatchBoundReserveReceipt(Checkout const& checkout) {
    assert(checkout.Reserve.Active && checkout.Reserve.Consumed==25);return reserveReceipt;
}
bool MatchBoundReserveReplay(std::uint32_t,std::uint32_t,std::string const&,
    std::vector<Mutation> const&,ReserveRequest) {return reserveReceipt;}
bool AppendCheckout(CharacterDatabaseTransaction const& tx,Checkout const& checkout) {
    assert(checkout.Realm==52 && checkout.Account==7 && checkout.Plan.Rows.at(0).After.Value==75);
    tx->statements+=2;return append;
}
}
int main() {
    WorldSession session;
    auto id=std::string(32,'a'); std::vector<Mutation> request{{975001,25,0}};
    auto run=[&](PurchaseResult expected,int expectedDelivery,int expectedCommit,bool deliveryAccepted=true) {
        int delivery=0, callbacks=0; CharacterDatabase.commits=0;
        Purchase(session,52,id,request,[&](auto const& tx){ ++delivery; ++tx->statements; return deliveryAccepted; },
            [&](auto actual){ ++callbacks; assert(actual==expected); });
        assert(callbacks==0);
        while(!pending.empty()) { auto next=std::move(pending.front()); pending.pop_front(); next(); }
        assert(callbacks==1 && delivery==expectedDelivery && CharacterDatabase.commits==expectedCommit);
        assert(receipts.empty());
    };
    balances=BalanceSnapshot{{975001,{100,4}}};
    reserveReceipt=false;
    receipts={request};run(PurchaseResult::Unresolved,0,0);
    receipts={std::vector<Mutation>{},request};run(PurchaseResult::Unresolved,1,1);
    CharacterDatabase.commitResult=false;
    receipts={std::vector<Mutation>{},request};run(PurchaseResult::Unresolved,1,1);
    CharacterDatabase.commitResult=true;reserveReceipt=true;
    receipts={std::vector<Mutation>{},request}; run(PurchaseResult::Committed,1,1);
    receipts={request}; run(PurchaseResult::AlreadyCommitted,0,0);
    receipts={std::vector<Mutation>{{975001,24,0}}}; run(PurchaseResult::Rejected,0,0);
    receipts={std::nullopt}; run(PurchaseResult::Unresolved,0,0);
    balances=std::nullopt; receipts={std::vector<Mutation>{}}; run(PurchaseResult::Unresolved,0,0);
    balances=BalanceSnapshot{{975001,{24,4}}}; receipts={std::vector<Mutation>{}};
    run(PurchaseResult::Rejected,0,0);
    balances=BalanceSnapshot{{975001,{100,4}}}; receipts={std::vector<Mutation>{}};
    run(PurchaseResult::Rejected,1,0,false);
    append=false; receipts={std::vector<Mutation>{}}; run(PurchaseResult::Rejected,0,0); append=true;
    CharacterDatabase.commitResult=false; receipts={std::vector<Mutation>{},std::vector<Mutation>{}};
    run(PurchaseResult::Rejected,1,1);
    receipts={std::vector<Mutation>{},request}; run(PurchaseResult::Committed,1,1);
    receipts={std::vector<Mutation>{},std::nullopt}; run(PurchaseResult::Unresolved,1,1);
    CharacterDatabase.commitResult=true; receipts={std::vector<Mutation>{},std::vector<Mutation>{}};
    run(PurchaseResult::Unresolved,1,1);
}
''')
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-fno-sanitize-recover=all', '-I', str(temp), '-I', str(stage / 'src/server/coa'), '-I', str(root / 'src/server/coa'),
                    str(stage / 'src/server/coa/Area52WalletPurchase.cpp'), str(temp / 'main.cpp'),
                    '-o', str(temp / 'check')], check=True)
    subprocess.run([str(temp / 'check')], check=True)
print('PASS actual staged purchase coordinator, bound receipt rejection and receipt replay, delivery rejection, insufficient funds, commit failure and uncertain readback')
