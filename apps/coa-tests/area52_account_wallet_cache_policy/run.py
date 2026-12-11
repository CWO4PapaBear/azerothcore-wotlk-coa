from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root / 'src/server/coa/AscensionCacheRewards.cpp').read_text()
start = source.index('    if (shared && attempt.copper)')
end = source.index('    if (shared)\n        rewards = std::move(physical);', start)
block = source[start:end]
prefix = r'''
#include <cassert>
#include <cstdint>
#include <limits>
#include <vector>
using uint32=std::uint32_t;
using int32=std::int32_t;
struct Session { bool trial=false; bool IsTrialAccount(){return trial;} unsigned GetAccountId(){return 7;} };
struct Player {Session session;Session* GetSession(){return &session;}};
struct Scripts {int calls=0;int32 change=0;bool replace=false;
 void OnPlayerMoneyChanged(Player*,int32& value){++calls;if(replace)value=change;}} scripts;
auto* sScriptMgr=&scripts;
constexpr int CONFIG_TRIAL_MONEY_CAP=1;
struct World {uint32 cap=0;uint32 getIntConfig(int){return cap;}} world;
auto* sWorld=&world;
struct Realm {struct {unsigned Realm=52;} Id;} realm;
namespace Area52::Wallet {
enum class CheckoutResult {Ready,Rejected};
struct Mutation {unsigned Currency;std::uint64_t Credit;};
struct Row {Mutation Change;struct {std::uint64_t Value;} After;};
struct Checkout {struct {std::vector<Row> Rows;} Plan;};
int prepares=0;bool reject=false;std::uint64_t before=100;
CheckoutResult PrepareSettlement(unsigned,unsigned,std::vector<Mutation> const& credits,Checkout& checkout){
 ++prepares;if(reject)return CheckoutResult::Rejected;checkout.Plan.Rows.clear();
 for(auto const& c:credits)checkout.Plan.Rows.push_back({c,{before+c.Credit}});
 return CheckoutResult::Ready;
}
}
struct Attempt {uint32 copper;};
bool apply(bool shared,Attempt const& attempt,Player* player,std::vector<Area52::Wallet::Mutation>& credits,
 Area52::Wallet::Checkout& checkout) {
'''
suffix = r'''
return true;}
int main(){
 using namespace Area52::Wallet;
 Player p;std::vector<Mutation> credits{{0,50},{975001,5}};
 Checkout checkout;checkout.Plan.Rows={{{0,50},{150}},{{975001,5},{999999}}};
 world.cap=150;p.session.trial=true;
 assert(apply(true,{50},&p,credits,checkout)&&scripts.calls==1&&prepares==0);
 world.cap=149;
 assert(!apply(true,{50},&p,credits,checkout)&&scripts.calls==2);
 p.session.trial=false;
 assert(apply(true,{50},&p,credits,checkout));
 scripts.replace=true;scripts.change=25;p.session.trial=true;world.cap=125;
 assert(apply(true,{50},&p,credits,checkout)&&prepares==1);
 assert(credits[0].Credit==25&&credits[1].Credit==5);
 reject=true;
 assert(!apply(true,{50},&p,credits,checkout)&&prepares==2);
 reject=false;scripts.change=0;
 assert(!apply(true,{50},&p,credits,checkout));
 scripts.change=-1;
 assert(!apply(true,{50},&p,credits,checkout));
 auto calls=scripts.calls;
 assert(!apply(true,{std::numeric_limits<uint32>::max()},&p,credits,checkout)&&scripts.calls==calls);
 assert(apply(false,{50},&p,credits,checkout)&&scripts.calls==calls);
 assert(apply(true,{0},&p,credits,checkout)&&scripts.calls==calls);
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(prefix + block + suffix)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS actual cache gold-policy block: one hook, adjusted credit, trial cap, failure preservation and legacy isolation')
