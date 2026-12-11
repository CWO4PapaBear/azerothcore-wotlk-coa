from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
text = (root / 'src/server/game/Handlers/CharacterHandler.cpp').read_text()
start = text.index('    m_playerLoading = true;\n    auto load = [this, playerGuid](bool ready)')
end = text.index('\nvoid WorldSession::HandlePlayerLoginFromDB(', start)
function = 'void WorldSession::BeginCharacterDatabaseLogin(ObjectGuid playerGuid)\n{\n' + text[start:end]
login = text[text.index('void WorldSession::HandlePlayerLoginOpcode('):start]
assert 'IsLegitCharacterForAccount' in login
assert 'FindOfflineSession(GetAccountId())' in login
code = r'''
#include <cassert>
#include <functional>
#include <memory>
#include <utility>
using ObjectGuid=unsigned;
bool configured=false, area52=false, clustered=false, initialize=true, runtimeReady=true;
unsigned initialized=0, queried=0, migrations=0;
std::function<void(bool)> complete;
struct Config {template<class T> T GetOption(char const*,bool fallback) {assert(!fallback);return configured;}} config;
auto sConfigMgr=&config;
struct Sidecar {bool ClusterModeEnabled(){return clustered;}} sidecar;
auto sToCloud9Sidecar=&sidecar;
struct Realm {struct {unsigned Realm=52;} Id;} realm;
namespace AscensionFreePick {bool Enabled(){return area52;}}
struct SQLQueryHolderBase {};
struct LoginQueryHolder:SQLQueryHolderBase {
    LoginQueryHolder(unsigned account,ObjectGuid guid){assert(account==7&&guid==123);}
    bool Initialize(){++initialized;return initialize;}
};
struct Query {std::shared_ptr<LoginQueryHolder> holder;template<class F> void AfterComplete(F callback){callback(*holder);}};
struct DB {Query DelayQueryHolder(std::shared_ptr<LoginQueryHolder> holder){++queried;return {holder};}} CharacterDatabase;
enum class LoginFailureReason {NoWorld};
struct WorldSession {
    bool m_playerLoading=false,kicked=false,bot=false;
    void* player=nullptr;
    unsigned failures=0,loaded=0;
    bool IsKicked(){return kicked;}
    void* GetPlayer(){return player;}
    bool IsBot(){return bot;}
    unsigned GetAccountId(){return 7;}
    void SendCharLoginFailed(LoginFailureReason){++failures;}
    Query AddQueryHolderCallback(Query q){return q;}
    void HandlePlayerLoginFromDB(LoginQueryHolder const&){++loaded;}
    void BeginCharacterDatabaseLogin(ObjectGuid);
};
namespace Area52::Wallet {
bool RuntimeReady(){return runtimeReady;}
bool RuntimeEnabled(){return configured;}
void PrepareFirstLogin(WorldSession& session,unsigned id,std::function<void(bool)> callback) {
    assert(id==52&&session.m_playerLoading);++migrations;complete=std::move(callback);
}
}
'''
cases = r'''
void reset(){runtimeReady=true;configured=false;area52=false;clustered=false;initialize=true;initialized=queried=migrations=0;complete={};}
int main(){
    for(bool blocked:{false,true}) {reset();runtimeReady=false;configured=blocked;area52=true;
     WorldSession s;s.BeginCharacterDatabaseLogin(123);
     assert(!s.m_playerLoading&&s.failures==1&&!migrations&&!initialized&&!queried&&!s.loaded&&!complete);}
    {reset();runtimeReady=false;WorldSession s;s.BeginCharacterDatabaseLogin(123);assert(s.loaded==1&&!s.failures&&!migrations);}
    {reset();runtimeReady=false;configured=area52=true;WorldSession s;s.bot=true;s.BeginCharacterDatabaseLogin(123);assert(s.loaded==1&&!s.failures&&!migrations);}

    {reset();WorldSession s;s.BeginCharacterDatabaseLogin(123);assert(s.loaded==1&&!migrations);}
    {reset();configured=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);assert(s.loaded==1&&!migrations);}
    {reset();configured=area52=true;WorldSession s;s.bot=true;s.BeginCharacterDatabaseLogin(123);assert(s.loaded==1&&!migrations);}
    {reset();configured=area52=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);
     assert(migrations==1&&s.m_playerLoading&&!initialized&&!queried&&!s.loaded);
     complete(true);assert(initialized==1&&queried==1&&s.loaded==1&&!s.failures);}
    {reset();configured=area52=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);complete(false);
     assert(!s.m_playerLoading&&s.failures==1&&!initialized&&!queried);}
    {reset();configured=area52=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);s.kicked=true;complete(true);
     assert(!s.m_playerLoading&&!queried&&!s.loaded);}
    {reset();configured=area52=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);s.player=&s;complete(true);
     assert(!s.m_playerLoading&&!queried&&!s.loaded);}
    {reset();configured=area52=true;initialize=false;WorldSession s;s.BeginCharacterDatabaseLogin(123);complete(true);
     assert(!s.m_playerLoading&&s.failures==1&&!queried);}
    {reset();configured=area52=clustered=true;WorldSession s;s.BeginCharacterDatabaseLogin(123);
     assert(!s.m_playerLoading&&s.failures==1&&!migrations&&!queried);}
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(code + function + cases)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS actual login scheduling method: migration before holder, loading guard, failures, disabled/mode/bot isolation')

print('RuntimeReady/RuntimeEnabled are caller boundary inputs; actual runtime lifecycle is covered by area52_account_wallet_runtime.')
