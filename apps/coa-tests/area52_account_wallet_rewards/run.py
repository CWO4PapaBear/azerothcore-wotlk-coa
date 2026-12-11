from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = r'''
#include "Area52WalletRewards.h"
#include <cassert>
struct Reward {std::uint32_t itemId;std::uint64_t count;int randomPropertyId=0;
 bool operator==(Reward const&)const=default;};
int main(){using namespace Area52::Wallet;
 auto currency=[](unsigned id){return id==975001||id==375250||id==97751||id==383080||id==383081;};
 std::vector<Reward> selected{{42,1,-13},{975001,5},{975001,7},{375250,9},{383080,2},{383081,1}};
 auto unchanged=selected;
 std::vector<Reward> physical;
 std::vector<Mutation> credits;
 assert(SplitRewardCurrencies(selected,123,currency,physical,credits));
 assert(selected==unchanged);
 assert(physical==std::vector<Reward>({{42,1,-13},{383080,2},{383081,1}}));
 assert(credits==std::vector<Mutation>({{0,0,123},{375250,0,9},{975001,0,12}}));
 auto before=credits;auto beforeItems=physical;
 assert(!SplitRewardCurrencies(std::vector<Reward>{{975001,MaximumBalance},{975001,1}},0,currency,physical,credits));
 assert(credits==before&&physical==beforeItems);
 assert(!SplitRewardCurrencies(std::vector<Reward>{{975001,1,4}},0,currency,physical,credits));
 assert(!SplitRewardCurrencies(std::vector<Reward>{{975001,0}},0,currency,physical,credits));
 assert(SplitRewardCurrencies(std::vector<Reward>{{97751,1}},0,currency,physical,credits));
 assert(physical.empty()&&credits==std::vector<Mutation>({{97751,0,1}}));
 assert(SplitRewardCurrencies(std::vector<Reward>{{42,1,3}},0,currency,physical,credits));
 assert(credits.empty()&&physical.size()==1);
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(source)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-I', str(root / 'src/server/coa'), str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
cache = (root / 'src/server/coa/AscensionCacheRewards.cpp').read_text()
cache = cache[cache.index('bool DeliverReserved('):cache.index('\nbool Deliver(')]
assert cache.index('AppendStoredMutation(transaction, committing, delivered)') < cache.index('AppendCheckout')
assert cache.index('AppendCheckout') < cache.index('CommitSettlement') < cache.index('attempt = delivered')
assert 'if (!shared && attempt.copper)' in cache
assert 'player->RequiresWalletRecovery()' in cache
print('PASS reward split: preserved pending selections, random-stat equipment, Essences, merged currency grants and overflow')
