from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
task = Path(__file__).resolve().parent

def extract(text, signature):
    start = text.index(signature)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

native = (root / 'src/server/coa/AscensionMysticEnchant.cpp').read_text()
base = root / 'apps/coa-tests/area52_steward_empowerment/lifecycle.cpp'
code = base.read_text().split('int main()')[0]
code = code.replace('#include <map>', '#include <algorithm>\n#include <map>\n#include <memory>\n#include <functional>\n#include <vector>')
pre, post = (task / 'login-support.cpp').read_text().split('@BASE@')
code = code.replace('struct State {bool Loaded=true,DraftResolved=true;std::set<uint32> Applied;};', 'struct State {bool Loaded=false,DraftResolved=true,Busy=false,CollectionDeferred=false;uint32 Generation=1,CollectionFallbackMs=0;std::set<uint32> Applied,Known;};')
code = code.replace('struct Aura{', 'struct ItemGuid{bool empty=true;bool IsEmpty()const{return empty;}};struct Aura{bool item=false;ItemGuid GetCastItemGUID()const{return {!item};}')
code = code.replace('template<class T>T* Get(char const*){return &state;}', 'template<class T>T* Get(char const*){return &state;}template<class T>T* GetDefault(char const*){return &state;}')
code = code.replace('struct Player{', 'struct Player{WorldSession session;Player(){session.owner=this;}WorldSession* GetSession(){return &session;}uint32 guid=1;')
code = code.replace('uint32 GetGUID()const{return 1;}', 'uint32 GetGUID()const{return guid;}')
code = code.replace('std::array<uint32,5>', 'std::array<uint32,20>')
code = code.replace('bool ValidateOwnedSlots(State const&,std::array<uint32,20>const&,uint32){return true;}', 'bool ValidateOwnedSlots(State const& state,std::array<uint32,20>const& slots,uint32){return std::all_of(slots.begin(),slots.end(),[&](uint32 id){return !id||state.Known.contains(id);});}')
code = code.replace('DataStore CustomData;', 'std::set<uint32> known;unsigned sharedCalls=0,stormCalls=0;bool replacementsReady=false;bool HasSpell(uint32 id)const{return known.contains(id);}bool HasActiveSpell(uint32 id)const{return HasSpell(id);}void SetTemporarySpellReplacement(uint32,uint32){}DataStore CustomData;')
wrapper = (task / 'login-wrapper.cpp').read_text()
sync = extract(native, 'void Synchronize(Player* player)')
assert sync.index('RefreshEpicReplacements(player);') < sync.index('Area52StormMystics::Synchronize(player);') < sync.index('AscensionFreePick::SynchronizeSharedTalentBuffs(player);')
code = code.replace('SYNCHRONIZE', wrapper + sync + '\n')
post = post.replace('@LOAD@', extract(native, 'void InitialKnown(Player* player, State& state)') + '\n' + extract(native, 'void Load(Player* player)'))
pre = pre.replace('struct WorldSession{', 'struct WorldSession{bool IsBot()const{return false;}')
point = code.index('struct State ')
code = code[:point] + pre + code[point:] + post
code=code.replace('void Synchronize(Player* player)', 'namespace Area52Carnage {void Synchronize(Player*) {}}\nnamespace Area52Ursoc {void Synchronize(Player*) {}}\nvoid Synchronize(Player* player)',1)
with tempfile.TemporaryDirectory() as folder:
    cpp = Path(folder) / 'login.cpp'
    exe = Path(folder) / 'login'
    cpp.write_text(code)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', str(cpp), '-o', str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
print('PASS actual asynchronous Mystic Load -> complete Synchronize for 954035/954218/982875: delayed/busy/repeated callback, missing/stale roots, empty and partial ownership collection, investment, GUID/generation/session rejection, independent item auras, other realm and out-of-world/dead restoration. DB results/session lifetime/catalog ownership APIs are adapters; actual database I/O, saved-slot loading and native independent-item ownership are not executed. Other mechanic helpers, including Storm Mystics Synchronize, are dispatch stubs; helper behavior has separate production-function coverage. Selected rows have no granted-spell fixture; full generic grant loops execute with an empty grant array.')
