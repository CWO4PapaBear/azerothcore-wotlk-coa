from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
stage = Path(os.environ.get('WALLET_BOUND_RESERVE_STAGE', root))
source = r'''
#include "Area52WalletBoundReserve.h"
#include <cassert>
using namespace Area52::Wallet;
int main()
{
    BoundReservePlan p;
    assert(PlanBoundReserve(40, 100, 120, 0, 25, 0, {}, true, p));
    assert(p.After == 95 && p.Consumed == 25 && p.Held == 140);
    assert(PlanBoundReserve(40, 100, 120, 0, 0, 100, {ReserveIntent::ClaimEscrow, 0}, true, p));
    assert(p.After == 120 && !p.Consumed && p.Held == 140);
    assert(!PlanBoundReserve(40, 100, 120, 0, 0, 101, {ReserveIntent::ClaimEscrow, 0}, true, p));
    assert(PlanBoundReserve(40, 100, 120, 0, 20, 0, {ReserveIntent::Transfer, 0}, true, p));
    assert(p.After == 120 && !p.Consumed);
    assert(!PlanBoundReserve(40, 100, 120, 0, 21, 0, {ReserveIntent::Transfer, 0}, true, p));
    assert(PlanBoundReserve(40, 100, 120, 0, 25, 0, {}, false, p));
    assert(p.After == 120 && !p.Consumed);
    assert(PlanBoundReserve(40, 100, 120, 0, 0, 25, {ReserveIntent::Spend, 25}, false, p));
    assert(p.After == 120 && !p.BoundCredit);
    assert(PlanBoundReserve(UINT32_MAX, 0, UINT32_MAX, 0, 0, 1, {ReserveIntent::Spend, 1}, true, p));
    assert(p.After == UINT64_C(4294967296));
    assert(!PlanBoundReserve(UINT64_MAX, 1, 0, 0, 0, 1, {}, true, p));
    assert(!PlanBoundReserve(1, 0, 0, UINT64_MAX, 0, 1, {}, true, p));
    auto previous = p;
    assert(!PlanBoundReserve(0, 0, 0, 0, 0, 1, {ReserveIntent::Spend, 2}, true, p));
    assert(p == previous);
    assert(!PlanBoundReserve(10, 0, 11, 0, 1, 0, {}, true, p));
    assert(PlanBoundReserve(UINT64_MAX, 0, UINT64_MAX, 0, 1, 0, {}, true, p));
    assert(p.After == UINT64_MAX - 1);
    assert(PlanBoundReserve(0, 100, 60, 0, 0, 0, {ReserveIntent::Spend, 0, 25, 0}, true, p));
    assert(p.After == 35 && p.Consumed == 25 && p.WalletBefore == 0);
    assert(PlanBoundReserve(0, 100, 60, 0, 0, 0, {ReserveIntent::Transfer, 0, 40, 0}, true, p));
    assert(p.After == 60 && !p.Consumed);
    assert(!PlanBoundReserve(0, 100, 60, 0, 0, 0, {ReserveIntent::Transfer, 0, 41, 0}, true, p));
    assert(PlanBoundReserve(0, 0, 0, 0, 0, 0, {ReserveIntent::Spend, 25, 0, 25}, true, p));
    assert(p.After == 25);
    assert(PlanBoundReserve(500, 100, 120, 0, 0, 0, {ReserveIntent::Deletion, 0, 100, 0}, true, p));
    assert(p.After == 20 && p.Consumed == 100 && p.WalletBefore == 500);
    std::vector<Amount> shares;
    assert(AllocateBoundRefund(7, 3, 4, shares));
    assert((shares == std::vector<Amount>{3, 2, 2}));
    assert(!AllocateBoundRefund(7, 3, 2, shares));
    assert((shares == std::vector<Amount>{3, 2, 2}));
    assert(AllocateBoundRefund(0, 2, 0, shares));
    assert((shares == std::vector<Amount>{0, 0}));
    assert(!AllocateBoundRefund(1, 0, 1, shares));
}
'''
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'test.cpp').write_text(source)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
        '-I', str(stage / 'src/server/coa' if stage == root else stage), '-I', str(root / 'src/server/coa'), str(path / 'test.cpp'),
        '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('PASS staged bound reserve spend, transfer, escrow, configuration, overflow and exact refund allocation')
