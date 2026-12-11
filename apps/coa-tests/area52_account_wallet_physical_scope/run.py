from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
stage=Path(os.environ['WALLET_BOUND_RESERVE_STAGE']).parent/'reserve-lifecycle-candidate' if 'WALLET_BOUND_RESERVE_STAGE' in os.environ else root/'src/server/coa'
s=(stage/'AscensionBazaarTokenReserve.cpp').read_text();body=s[s.index('AscensionBazaarTokenReserve::SpendScope::SpendScope'):]
source=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;inline uint32 spendDepth=0,spent=0,calls=0;inline bool enabled=true;
struct Player{uint32 physical=100,wallet=999;uint32 GetPhysicalItemCount(uint32,bool){return physical;}uint32 GetItemCount(uint32,bool){return wallet;}};
namespace AscensionBazaarTokenReserve{constexpr uint32 TOKEN_ITEM=975001;bool IsEnabled(){return enabled;}void OnSpent(Player*,uint32 n){spent+=n;++calls;}
struct SpendScope{Player*_player;uint32 _before;SpendScope(Player*,uint32);~SpendScope();};}
'''+body+r'''
int main(){using namespace AscensionBazaarTokenReserve;Player p;
{SpendScope outer(&p,TOKEN_ITEM);{SpendScope inner(&p,TOKEN_ITEM);p.physical-=7;}assert(!calls);}assert(calls==1&&spent==7&&p.wallet==999);
{SpendScope transfer(&p,1);p.physical-=3;}assert(calls==1);
{SpendScope scope(&p,TOKEN_ITEM);p.wallet-=40;}assert(calls==1);
enabled=false;{SpendScope scope(&p,TOKEN_ITEM);p.physical-=1;}assert(calls==1);
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(source);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual SpendScope: physical rather than virtual balance, nested consumption once, wallet-only debit no double count, disabled isolation')
