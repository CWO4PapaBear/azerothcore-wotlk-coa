"""Copy with client-runtime.py/fixture to apps/coa-tests/area52-trick-client/.

Run only via tools/verify_all.py --stages harness --harness area52-trick-client.
The fixture compiles the actual candidate transport and Aura callbacks with CXX
native API adapters; it never launches a worldserver or modifies installed data.
"""
from pathlib import Path
import subprocess, sys, tempfile

here=Path(__file__).resolve().parent
root=here.parents[2]
if not (root/'tools/verify_all.py').is_file():raise RuntimeError('wrapper must be installed under candidate apps/coa-tests/area52-trick-client')
with tempfile.TemporaryDirectory(prefix='area52-trick-client-runtime-') as directory:
 subprocess.run([sys.executable,'-B',str(here/'client-runtime.py'),'--source',str(root),'--build-dir',directory],check=True)
print('PASS actual Trick client transport, mirror/state lifecycle, and native Aura charge/effect callbacks; world/session/catalog and aura-membership adapters are explicit.')

# Exercise the merged login and reconnect call sites with a recording session adapter.
import os
handler=(root/'src/server/game/Handlers/CharacterHandler.cpp').read_text()
compat=(root/'src/server/coa/AscensionCompat.cpp').read_text()
begin=handler.index('    sScriptMgr->OnPlayerLogin(pCurrChar);')
refresh='    Area52TrickClient::Refresh(pCurrChar);'
end=handler.index(refresh,begin)+len(refresh)
assert handler.index('m_playerLoading = false;',handler.index('void WorldSession::HandlePlayerLoginFromDB(')) < begin
assert end < handler.index('sScriptMgr->OnPlayerFirstLogin(pCurrChar);',begin)
reconnect=handler.index('    m_playerLoading = false;',handler.index('void WorldSession::HandlePlayerLoginToCharInWorld('))
reconnected=handler.index(refresh,reconnect)+len(refresh)
late=compat.index('        if ((learnedAny || completed) && player->RestoreDeferredActionButtons(completed))')
sent='player->SendInitialActionButtons();'
late_end=compat.index(sent,late)+len(sent)
code=r'''
#include <cassert>
#include <string>
std::string events;
bool m_playerLoading=false;
struct Player {
    bool pending, area, ready;
    bool IsActionButtonFinalizationDeferred() const { return pending; }
    bool RestoreDeferredActionButtons(bool finalize) {
        events += finalize ? 'F' : 'D';
        return ready;
    }
    void SendInitialActionButtons() { events += 'S'; }
};
struct Scripts { void OnPlayerLogin(Player*) { events += 'L'; } } scripts, *sScriptMgr=&scripts;
namespace Area52TrickClient {
    void Refresh(Player* p) { assert(!m_playerLoading); if (p->area) events += 'R'; }
}
void login(Player* pCurrChar) { @LOGIN@ }
void reconnect(Player* pCurrChar) { @RECONNECT@ }
void late(Player* player,bool learnedAny,bool completed) { @LATE@ }
int main() {
    for(bool realm : {false,true}) {
        Player p{false,realm,true};
        events.clear();
        login(&p);
        assert(events == (realm ? "LFSR" : "LFS"));
        events.clear();
        p.pending=true; p.ready=false;
        login(&p);
        late(&p,false,false);
        assert(events == (realm ? "LDR" : "LD"));
        p.ready=true;
        late(&p,true,true);
        assert(events == (realm ? "LDRFS" : "LDFS"));
        events.clear(); m_playerLoading=true;
        reconnect(&p);
        assert(!m_playerLoading && events == (realm ? "R" : ""));
    }
}
'''
code=code.replace('@LOGIN@',handler[begin:end]).replace('@RECONNECT@',handler[reconnect:reconnected]).replace('@LATE@',compat[late:late_end])
with tempfile.TemporaryDirectory(prefix='login-order-') as directory:
    cpp=Path(directory)/'order.cpp'
    cpp.write_text(code)
    exe=cpp.with_suffix('')
    subprocess.run([os.environ.get('CXX','c++'),'-std=c++17',str(cpp),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('PASS login, deferred completion and reconnect ordering with simulated button readiness and realm state')
