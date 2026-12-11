from pathlib import Path
import subprocess,tempfile,os
root=Path(__file__).resolve().parents[3]
mode=os.environ.get('WALLET_RESERVE_TEST','baseline')
if mode=='baseline':
    text=(root/'src/server/coa/AscensionBazaarTokenReserve.cpp').read_text()
    start=text.index('void AscensionBazaarTokenReserve::AddReserve(')
    end=text.index('\nvoid AscensionBazaarTokenReserve::OnSpent',start)
    body=text[start:end]
    source=r'''
#include <cstdint>
#include <mutex>
#include <cassert>
using uint32=std::uint32_t;
struct Session { uint32 GetAccountId(){return 1;} };
struct Player { Session s; Session* GetSession(){return &s;} };
std::mutex reserveLock;
uint32 reserve=UINT32_MAX;
uint32& ReserveRef(uint32){return reserve;}
void Store(uint32,uint32 value){reserve=value;}
namespace AscensionBazaarTokenReserve { bool IsEnabled(){return true;} void AddReserve(Player*,uint32); }
'''+body+r'''
int main(){Player p; AscensionBazaarTokenReserve::AddReserve(&p,1); assert(std::uint64_t(reserve)==UINT64_C(4294967296));}
'''
else:
    source=r'''
#include "Area52WalletReservePolicy.h"
#include <cassert>
using namespace Area52::Wallet;
int main(){
    ReservePlan p{99,99};
    assert(PlanReserve(100,60,25,0,0,p)&&p.After==35&&p.Consumed==25);
    assert(PlanReserve(100,60,75,0,0,p)&&p.After==0&&p.Consumed==60);
    assert(PlanReserve(UINT64_MAX,UINT64_MAX,1,0,0,p)&&p.After==UINT64_MAX-1);
    assert(PlanReserve(UINT64_MAX-1,UINT64_MAX-1,0,1,1,p)&&p.After==UINT64_MAX);
    assert(PlanReserve(4294967295ULL,4294967295ULL,0,1,1,p)&&p.After==4294967296ULL);
    p={99,99};
    assert(!PlanReserve(100,60,101,0,0,p)&&p.After==99);
    assert(!PlanReserve(100,101,0,0,0,p)&&p.After==99);
    assert(!PlanReserve(100,60,0,1,2,p)&&p.After==99);
    assert(!PlanReserve(UINT64_MAX,0,0,1,0,p)&&p.After==99);
    assert(PlanReserve(100,60,25,25,25,p)&&p.After==60);
    assert(PlanReserve(25,0,0,75,60,p)&&p.After==60);
    assert(CanTransfer(100,60,40));
    assert(!CanTransfer(100,60,41));
    assert(!CanTransfer(100,101,0));
    assert(CanTransfer(UINT64_MAX,0,UINT64_MAX));
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(source)
    args=['c++','-std=c++20','-Wall','-Wextra','-Werror']
    if mode!='baseline':args+=['-I',os.environ['WALLET_RESERVE_CANDIDATE']]
    subprocess.run(args+[str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS reserve policy '+mode)
