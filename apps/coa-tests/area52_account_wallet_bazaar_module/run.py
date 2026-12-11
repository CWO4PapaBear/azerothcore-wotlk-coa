from pathlib import Path
import hashlib, os, subprocess, tempfile

root = Path(__file__).resolve().parents[3]
source = Path(os.environ.get('BAZAAR_DELIVERY_SOURCE', root / 'modules/mod-ethereal-bazaar/src/EtherealBazaarTokens.cpp'))
text = source.read_text()
body = text[text.index('    void Deliver('):text.index('    void FlushPending(')]
adapter = r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <limits>
#include <vector>
using uint32 = std::uint32_t; using uint64 = std::uint64_t;
constexpr uint32 BAZAAR_TOKEN_ITEM=975001, NULL_BAG=0, NULL_SLOT=0, MAX_MAIL_ITEMS=12;
struct Item {};
struct ItemTemplate { uint32 GetMaxStackSize() const { return 20; } };
struct ItemPosCount { uint32 count; }; using ItemPosCountVec=std::vector<ItemPosCount>;
struct ObjectMgr { bool present=true; ItemTemplate item; ItemTemplate const* GetItemTemplate(uint32) { return present?&item:nullptr; } } manager;
auto sObjectMgr=&manager;
struct Player {
 bool shared=true, fail=false; uint32 cap=100, wallet=0, claimed=0, giveCalls=0, claimCalls=0;
 uint32 capacity=100, physical=0, mailed=0, notices=0; Item item;
 void CanStoreNewItem(uint32,uint32,ItemPosCountVec& dest,uint32,uint32 amount) { if(capacity) dest.push_back({std::min(amount,capacity)}); }
 Item* StoreNewItem(ItemPosCountVec const& dest,uint32,bool) { for(auto p:dest) physical+=p.count; return &item; }
 void SendNewItem(Item*,uint32,bool,bool) { ++notices; }
 void SendItemRetrievalMail(uint32,uint32 count) { mailed+=count; }
};
namespace Area52::Wallet { bool UsesSharedCurrency(Player const& p,uint32) { return p.shared; } }
namespace AscensionBazaarTokenCap {
 uint32 Claim(Player* p,uint32 n) { ++p->claimCalls; auto count=std::min(n,p->cap); p->claimed+=count; return count; }
 uint32 Give(Player* p,uint32 n) { ++p->giveCalls; if(p->fail) return 0; auto count=std::min(n,p->cap); p->wallet+=count; p->claimed+=count; return count; }
}
'''
tests = r'''
int main() {
 { Player p; Deliver(&p,5,false); assert(p.wallet==5 && p.claimed==5 && p.giveCalls==1 && p.claimCalls==0 && !p.physical && !p.mailed); }
 { Player p; p.cap=2; Deliver(&p,5,true); assert(p.wallet==2 && p.claimed==2 && !p.physical && !p.mailed); }
 { Player p; p.cap=0; Deliver(&p,5,true); assert(!p.wallet && !p.claimed && !p.physical && !p.mailed); }
 { Player p; p.fail=true; Deliver(&p,5,true); assert(!p.wallet && !p.claimed && !p.physical && !p.mailed && p.giveCalls==1); }
 { Player p; Deliver(&p,0,true); assert(!p.giveCalls && !p.claimCalls); }
 { Player p; manager.present=false; Deliver(&p,5,true); assert(!p.giveCalls && !p.claimCalls); manager.present=true; }
 { Player p; p.shared=false; Deliver(&p,5,true); assert(p.physical==5 && p.claimed==5 && p.notices==1 && !p.wallet && !p.giveCalls); }
 { Player p; p.shared=false; p.capacity=2; Deliver(&p,5,false); assert(p.physical==2 && p.mailed==3 && p.claimed==5 && !p.notices && !p.giveCalls); }
}
'''
with tempfile.TemporaryDirectory(prefix='wallet-bazaar-delivery-') as d:
    p = Path(d)
    (p/'test.cpp').write_text(adapter+body+tests)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-fsanitize=undefined',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual module Deliver dispatch: shared grant, zero/capped/refused, no physical fallback; unchanged legacy inventory/mail/announcement.')
print('Source SHA256:', hashlib.sha256(source.read_bytes()).hexdigest())
print('Boundary: Give transaction internals tested by wallet token-cap harness and native quest; this adapter tests module routing only.')
