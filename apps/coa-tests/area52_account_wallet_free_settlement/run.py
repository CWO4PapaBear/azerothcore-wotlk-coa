from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
source=r'''
#include "Area52WalletOperation.h"
#include <cassert>
using namespace Area52::Wallet;
int main(){
    OperationPlan p;
    assert(PlanOperation({},{{0,0,0}},{},p)==OperationResult::Ready);
    assert(p.Rows.size()==1&&p.Rows[0].After.Value==0&&p.Rows[0].After.Revision==1);
    assert(PlanOperation({{0,{UINT64_MAX,4}}},{{0,0,0}},{},p)==OperationResult::Ready);
    assert(p.Rows[0].After.Value==UINT64_MAX&&p.Rows[0].After.Revision==5);
    assert(PlanOperation({},{{0,0,0}},{{0,0,0}},p)==OperationResult::AlreadyCommitted);
    assert(PlanOperation({},{{0,0,0}},{{0,1,0}},p)==OperationResult::ReceiptConflict);
    assert(PlanOperation({},{{975001,0,0}},{},p)==OperationResult::InvalidRequest);
    assert(PlanOperation({},{{0,0,0},{975001,0,1}},{},p)==OperationResult::InvalidRequest);
    assert(PlanOperation({},{{383080,0,0}},{},p)==OperationResult::InvalidRequest);
    assert(PlanOperation({{0,{0,UINT64_MAX}}},{{0,0,0}},{},p)==OperationResult::RevisionExhausted);
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(source)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS explicit free-operation receipt: no balance change, exact retry, uint64 max and revision guard, no implicit mixed/other-currency zero mutations')
