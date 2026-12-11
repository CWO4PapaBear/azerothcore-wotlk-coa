from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('#pragma once\n#include <memory>\ntemplate<class T>struct Transaction;class CharacterDatabaseConnection;\nusing CharacterDatabaseTransaction=std::shared_ptr<Transaction<CharacterDatabaseConnection>>;\n')
    (temp / 'Config.h').write_text('''#pragma once
struct Config {bool enabled=true;template<class T>T GetOption(char const*,bool){return enabled;}};
inline Config config;inline Config* sConfigMgr=&config;
''')
    (temp / 'WorldSession.h').write_text('''#pragma once
#include <cstdint>
struct WorldSession {
    bool bot=false;
    std::uint32_t GetAccountId() const { return 7; }
    bool IsBot() const { return bot; }
};
''')
    (temp / 'Player.h').write_text('''#pragma once
#include "WorldSession.h"
#include "Area52WalletPending.h"
struct Player {
    WorldSession session;
    bool recovery=false;bool RequiresWalletRecovery()const{return recovery;}
    bool area52=true;std::shared_ptr<Area52::Wallet::PendingState> state;unsigned saves=0;auto GetAccountWalletState()const{return state;}void SaveToDB(bool,bool){++saves;}
    WorldSession* GetSession() { return &session; }
    WorldSession const* GetSession()const { return &session; }
};
''')
    (temp / 'AscensionFreePick.h').write_text('''#pragma once
#include "Player.h"
namespace AscensionFreePick { inline bool Applies(Player* p) { return p->area52; } }
''')
    (temp / 'Realm.h').write_text('''#pragma once
struct RealmId { unsigned Realm=52; };
struct RealmData { RealmId Id; };
inline RealmData realm;
''')
    (temp / 'ScriptMgr.h').write_text('''#pragma once
#include "Player.h"
#include <initializer_list>
#include <string>
using uint32=std::uint32_t;
inline constexpr uint32 CHAT_MSG_WHISPER=1,LANG_ADDON=2;
inline constexpr int PLAYERHOOK_CAN_PLAYER_USE_PRIVATE_CHAT=1,PLAYERHOOK_ON_LOGOUT=2,PLAYERHOOK_ON_UPDATE=3;
struct WorldScript;
inline WorldScript* registeredWorld=nullptr;
struct WorldScript {
    WorldScript(char const*) { registeredWorld=this; }
    virtual ~WorldScript()=default;
    virtual void OnStartup()=0;
    virtual void OnAfterConfigLoad(bool){};
};
struct PlayerScript;
inline PlayerScript* registered=nullptr;
struct PlayerScript {
    PlayerScript(char const*,std::initializer_list<int>) { registered=this; }
    virtual ~PlayerScript()=default;
    virtual bool OnPlayerCanUseChat(Player*,uint32,uint32,std::string&,Player*)=0;
    virtual void OnPlayerLogout(Player*)=0;virtual void OnPlayerUpdate(Player*,uint32)=0;
};
''')
    snapshot=(root/'src/server/coa/Area52WalletSnapshot.cpp').read_text()
    gate=snapshot[snapshot.index('bool CanPublishSnapshot('):snapshot.index('void PublishWalletUnavailable(')]
    assert snapshot.count('if (!CanPublishSnapshot(')==3
    (temp / 'gate.inc').write_text(gate)
    (temp / 'main.cpp').write_text('''#include "Area52WalletSnapshot.h"
#include "ScriptMgr.h"
#include "Config.h"
#include <cassert>
int calls=0, catalogLoads=0, unavailable=0;
namespace AscensionFreePick { bool Applies(Player const* p) { return p->area52; } }
namespace Area52::Wallet {
bool runtimeReady=true,runtimeEnabled=true;
bool RuntimeReady(){return runtimeReady;} bool RuntimeEnabled(){return runtimeEnabled;}
void InitializeRuntime(){} void ReloadRuntime(){}
#include "gate.inc"
void PublishWalletUnavailable(WorldSession&){++unavailable;}
bool flushReady=true,resolveReady=true;unsigned flushes=0;bool FlushPending(Player&){++flushes;return flushReady;}bool ResolvePending(Player&,bool){return resolveReady;}
bool LoadCurrencyCatalog() { ++catalogLoads; return true; }
void PublishSnapshot(WorldSession&,std::uint32_t realm,std::string token) {
    assert(realm==52 && token=="123"); ++calls;
}
}
void AddArea52WalletScripts();
int main() {
    AddArea52WalletScripts(); assert(registered && registeredWorld && catalogLoads==0);
    registeredWorld->OnStartup(); assert(catalogLoads==1);
    Player player,other;
    auto send=[&](std::string message,Player* receiver=nullptr,uint32 type=1,uint32 language=2) {
        return registered->OnPlayerCanUseChat(&player,type,language,message,receiver ? receiver : &player);
    };
    assert(send("ordinary chat"));
    assert(send("A52WALLET\\tGET|123",nullptr,3));
    assert(send("A52WALLET\\tGET|123",nullptr,1,0));
    assert(!send("A52WALLET\\tGET|123",&other) && calls==0);
    assert(!send("A52WALLET\\tGET|123") && calls==0 && unavailable==1);
    player.state=std::make_shared<Area52::Wallet::PendingState>();
    Area52::Wallet::runtimeEnabled=false;assert(!send("A52WALLET\\tGET|123")&&calls==0&&unavailable==2);Area52::Wallet::runtimeEnabled=true;
    config.enabled=false;assert(Area52::Wallet::CanPublishSnapshot(player));config.enabled=true;
    Area52::Wallet::runtimeReady=false;assert(!Area52::Wallet::CanPublishSnapshot(player));Area52::Wallet::runtimeReady=true;
    player.recovery=true;assert(!send("A52WALLET\\tGET|123")&&calls==0&&unavailable==3);player.recovery=false;
    player.area52=false; assert(!send("A52WALLET\\tGET|123") && calls==0); player.area52=true;
    player.session.bot=true; assert(!send("A52WALLET\\tGET|123") && calls==0); player.session.bot=false;
    for(auto message:{"A52WALLET\\tGET|", "A52WALLET\\tGET|1|2", "A52WALLET\\tSPEND|123", "A52WALLET\\tGET|-1"})
        assert(!send(message) && calls==0);
    assert(!send("A52WALLET\\tGET|123") && calls==1);
    assert(!send("A52WALLET\\tGET|123") && calls==1);
    registered->OnPlayerLogout(&player);
    assert(!send("A52WALLET\\tGET|123") && calls==2);
    player.state=std::make_shared<Area52::Wallet::PendingState>();
    registered->OnPlayerUpdate(&player,1);assert(player.saves==0);
    player.state->Changes.emplace(0,Area52::Wallet::Mutation{0,0,5});
    registered->OnPlayerUpdate(&player,1);assert(player.saves==1);
    Area52::Wallet::resolveReady=false;registered->OnPlayerUpdate(&player,1);assert(player.saves==1);
    registered->OnPlayerLogout(&player);Area52::Wallet::flushReady=false;
    assert(!send("A52WALLET\\tGET|123") && calls==2 && Area52::Wallet::flushes==3);
    delete registered;
    delete registeredWorld;
}
''')
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-fno-sanitize-recover=all', '-I', str(temp), '-I', str(root / 'src/server/coa'),
                    str(root / 'src/server/coa/Area52WalletScripts.cpp'), str(temp / 'main.cpp'),
                    '-o', str(temp / 'check')], check=True)
    subprocess.run([str(temp / 'check')], check=True)
print('PASS actual wallet chat handler: self-only read requests, Area 52/bot isolation, payload validation, throttling and logout cleanup')


print('Runtime mode is an explicit caller boundary fixture here; actual startup/reload behavior is qualified separately by area52_account_wallet_runtime.')
