from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'incoming-currency-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/coa'
text=(stage/'Area52WalletBoundReserveDatabase.cpp').read_text();a=text.index('bool MatchBoundReserveReplay(');replay=text[a:text.index('\n}\n}',a)+2]
source=r'''
#include "Area52WalletBoundReserve.h"
#include "Area52WalletReserveSequence.h"
#include <cassert>
#include <algorithm>
#include <array>
#include <memory>
#include <string>
using namespace Area52::Wallet;
constexpr int CHAR_SEL_A52_BOUND_RESERVE_RECEIPT=1;
struct Field{Amount value=0;template<class T>T Get(){return T(value);}};struct ResultRows{std::array<Field,9>fields;Field*Fetch(){return fields.data();}};
struct Statement{template<class T>void SetData(int,T){}};struct Database{Statement stmt;std::shared_ptr<ResultRows>rows=std::make_shared<ResultRows>();Statement*GetPreparedStatement(int){return &stmt;}auto Query(Statement*){return rows;}}CharacterDatabase;
namespace Area52::Wallet{
'''+replay+r'''
}
int main(){BoundReservePlan plan,again;assert(PlanBoundReserve(10,40,50,0,0,40,{ReserveIntent::ClaimEscrow,0},true,plan));assert(plan.After==50&&!plan.Consumed&&plan.Held==50&&plan.PhysicalDebit==40&&!plan.PhysicalCredit);
Amount physicalAfter,walletAfter;assert(Apply(40,plan.PhysicalDebit,plan.PhysicalCredit,physicalAfter)==Result::Success&&physicalAfter==0);assert(Apply(10,0,40,walletAfter)==Result::Success&&walletAfter+physicalAfter==plan.Held);
assert(PlanBoundReserve(10,40,50,0,0,40,{ReserveIntent::ClaimEscrow,0,40,0},true,again)&&again==plan);
assert(!PlanBoundReserve(10,40,50,0,0,40,{ReserveIntent::ClaimEscrow,0,39,0},true,again));assert(!PlanBoundReserve(10,40,50,0,0,41,{ReserveIntent::ClaimEscrow,0},true,again));
auto&f=CharacterDatabase.rows->fields;f[0].value=50;f[2].value=50;f[5].value=2;f[6].value=1;f[7].value=40;
assert(MatchBoundReserveReplay(52,7,std::string(32,'a'),{{BazaarToken,0,40}},{ReserveIntent::ClaimEscrow,0}));
assert(!MatchBoundReserveReplay(52,7,std::string(32,'a'),{{BazaarToken,0,40}},{ReserveIntent::ClaimEscrow,0,39,0}));f[7].value=0;assert(!MatchBoundReserveReplay(52,7,std::string(32,'a'),{{BazaarToken,0,40}},{ReserveIntent::ClaimEscrow,0}));
ReserveSequencePlan sequence;std::vector<ReserveStep>steps{{ReserveIntent::Transfer,0,0,0,10,0},{ReserveIntent::Deletion,0,0,0,5,0}};
assert(PlanBoundReserveSequence(0,20,10,0,steps,true,sequence)&&sequence.Reserve.After==5&&sequence.Reserve.Consumed==5&&sequence.Reserve.PhysicalDebit==15&&ValidateBoundReserveSequence(sequence));
assert(!PlanBoundReserveSequence(0,20,15,0,steps,true,sequence));
assert(PlanBoundReserveSequence(0,20,15,0,{{ReserveIntent::Deletion,0,0,0,15,0}},true,sequence)&&sequence.Reserve.After==0);
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(source);subprocess.run(['c++','-std=c++20','-I',str(stage),'-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual claim planner/replay: escrow-to-ledger conservation and normalized physical receipt, invalid replay rejection; ordered foreign return then true deletion preserves provenance')
