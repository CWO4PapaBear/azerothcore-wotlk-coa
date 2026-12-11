from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
spell = (root / 'src/server/game/Spells/Spell.cpp').read_text()
effects = (root / 'src/server/game/Spells/SpellEffects.cpp').read_text()
pending = (root / 'src/server/coa/Area52WalletPending.cpp').read_text()
storage = (root / 'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
finish = spell[spell.index('bool Spell::CommitWalletItemRewards('):spell.index('void Spell::finish(bool ok)')]
hold = pending[pending.index('bool IsPendingHeld('):pending.index('bool FlushPending(')]
create = effects[effects.index('void Spell::DoCreateItem('):effects.index('void Spell::EffectCreateItem(')]
assert 'QueueCurrency(*player, newitemid, 0, addNumber)' in create
assert 'GrantItemCurrency' not in create
assert 'm_walletItemRewards.push_back' in create
assert spell.index('if (!TakeReagents())') < spell.index('    PrepareTriggersExecutedOnHit();')
reagents = spell[spell.index('bool Spell::TakeReagents()'):spell.index('void Spell::HandleThreatSpells()')]
assert reagents.index('QueueCurrencies') < reagents.index('DestroyItemCount') < reagents.index('FlushPending')
for marker in ('void Player::SaveToDB(CharacterDatabaseTransaction trans',
               'void Player::SaveGoldToDB(', 'void Player::SaveInventoryAndGoldToDB(',
               'bool Player::AppendInventoryAndGoldSnapshot('):
    body = storage[storage.index(marker):]
    assert body.index('IsPendingHeld') < body.index('return;') if marker.startswith('void') else body.index('IsPendingHeld') < body.index('return false;')
prefix = r'''
#include <cassert>
#include <cstdint>
#include <limits>
#include <map>
#include <memory>
#include <set>
#include <vector>
using uint32=std::uint32_t;
using ObjectGuid=unsigned;
constexpr int TRIGGERED_IGNORE_CAST_ITEM=1;
constexpr int ACHIEVEMENT_CRITERIA_TYPE_OWN_ITEM=1;
struct State {unsigned Holds=0;};
struct Tx {bool valid=true;};
using CharacterDatabaseTransaction=std::shared_ptr<Tx>;
struct Session {unsigned account=1;unsigned GetAccountId(){return account;}void KickPlayer(char const*){}};
struct Player {
 std::shared_ptr<State> state=std::make_shared<State>();Session session;
 bool recovery=false,teleport=false,resolve=true;unsigned source=1,saved=99,notifications=0;
 auto GetAccountWalletState()const{return state;}Session* GetSession(){return &session;}
 bool RequiresWalletRecovery(){return recovery;}void RequireWalletRecovery(){recovery=true;}
 bool IsBeingTeleportedFar(){return teleport;}
 void SaveToDB(CharacterDatabaseTransaction t,bool,bool){if(state->Holds){t->valid=false;return;}saved=source;}
 void AddKnownCurrency(unsigned){++notifications;}void ItemAddedQuestCheck(unsigned,unsigned){++notifications;}
 void UpdateAchievementCriteria(int,unsigned,unsigned){++notifications;}void UpdateCraftSkill(unsigned){++notifications;}
};
namespace Area52::Wallet {
bool ResolvePending(Player&p,bool){return p.resolve&&!p.recovery;}
bool AppendPending(Player&p,CharacterDatabaseTransaction t){return !p.state->Holds&&t->valid;}
}
std::map<unsigned,Player*> players;
namespace ObjectAccessor {Player* FindConnectedPlayer(unsigned g){return players[g];}}
struct Future {void get(){}};struct Async {Future m_future;};
struct Database {auto BeginTransaction(){return std::make_shared<Tx>();}Async AsyncCommitTransaction(CharacterDatabaseTransaction t){assert(t->valid);return {};}} CharacterDatabase;
struct Info {unsigned Id=399200;};
struct Spell {
 std::set<ObjectGuid> m_walletItemRecipients;
 struct Reward {ObjectGuid Recipient;unsigned Item,Count;bool CraftSkill;};
 std::vector<Reward> m_walletItemRewards;void* m_CastItem=nullptr;Info info;Info* m_spellInfo=&info;
 bool HasTriggeredCastFlag(int){return false;}bool CommitWalletItemRewards(bool);
};
'''
tests = r'''
int main(){using namespace Area52::Wallet;
 Player p;players[1]=&p;
 assert(HoldPending(p)&&IsPendingHeld(p));
 Spell s;s.m_walletItemRecipients={1};s.m_walletItemRewards={{1,375250,1000,true}};
 s.m_CastItem=&p;assert(s.CommitWalletItemRewards(true));assert(p.saved==99&&p.notifications==0&&p.state->Holds==1);
 p.source=0;s.m_CastItem=nullptr;assert(s.CommitWalletItemRewards(true));
 assert(p.saved==0&&p.notifications==4&&!p.state->Holds&&s.m_walletItemRecipients.empty());
 assert(s.CommitWalletItemRewards(true)&&p.notifications==4);
 Player canceled;players[2]=&canceled;assert(HoldPending(canceled));
 Spell c;c.m_walletItemRecipients={2};assert(!c.CommitWalletItemRewards(false));
 assert(canceled.recovery&&!canceled.state->Holds&&canceled.saved==99);
 Player nested;players[3]=&nested;assert(HoldPending(nested)&&HoldPending(nested));
 Spell n;n.m_walletItemRecipients={3};assert(!n.CommitWalletItemRewards(true));
 assert(nested.recovery&&nested.state->Holds==1&&nested.saved==99);ReleasePending(nested);
 Player unresolved;unresolved.resolve=false;assert(!HoldPending(unresolved)&&!unresolved.state->Holds);
 Player failed;players[4]=&failed;assert(HoldPending(failed));failed.resolve=false;
 Spell f;f.m_walletItemRecipients={4};assert(!f.CommitWalletItemRewards(true));assert(failed.recovery);
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(prefix + '\nnamespace Area52::Wallet {\n' + hold + '}\n' + finish + tests)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS extracted native spell finalizer and hold lifecycle; caller-order assertions; full spell engine remains native scenario coverage')
