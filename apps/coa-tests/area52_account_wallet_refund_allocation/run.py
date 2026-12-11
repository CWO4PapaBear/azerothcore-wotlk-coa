from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
source=r'''
#include "Area52WalletRefundAllocation.h"
#include <cassert>
#include <numeric>
using namespace Area52::Wallet;
int main()
{
    for (unsigned units=1;units<=255;++units)
        for (Amount total : {Amount(0),Amount(1),Amount(23),Amount(25),Amount(2147483647)})
        {
            OperationPlan payment{{{{0,total,0},{total,0},{0,1}}}};
            std::vector<std::uint32_t> shares;
            assert(AllocateRefundGold(payment,units,shares));
            assert(shares.size()==units);
            assert(std::accumulate(shares.begin(),shares.end(),Amount(0))==total);
            assert(shares.front()-shares.back()<=1);
        }
    std::vector<std::uint32_t> out{99};
    OperationPlan empty;
    assert(!AllocateRefundGold(empty,0,out)&&out[0]==99);
    assert(!AllocateRefundGold(empty,256,out)&&out[0]==99);
    OperationPlan invalid{{{{0,0,10},{0,0},{10,1}}}};
    assert(!AllocateRefundGold(invalid,2,out)&&out[0]==99);
    OperationPlan tooLarge{{{{0,UINT64_MAX,0},{UINT64_MAX,0},{0,1}}}};
    assert(!AllocateRefundGold(tooLarge,1,out)&&out[0]==99);
    OperationPlan honorOnly{{{{43308,30000,0},{40000,0},{10000,1}}}};
    assert(AllocateRefundGold(honorOnly,2,out)&&out==std::vector<std::uint32_t>({0,0}));
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(source)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS refund allocation: exact total, per-item distribution, hook-adjusted paid total, honor-only and fail-before-output guards')
