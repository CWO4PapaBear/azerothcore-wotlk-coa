from pathlib import Path
import json
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]
REL = 'src/server/coa/AscensionClassMechanics.cpp'


def function(text, name):
    start = text.index(name)
    begin = text.index('{', start)
    end, depth = begin + 1, 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]


def records(path, fields):
    raw = path.read_bytes()
    magic, count, actual, size, strings = struct.unpack_from('<4s4I', raw)
    assert magic == b'WDBC' and actual == fields and size == fields * 4 and not strings
    return [struct.unpack_from('<' + 'I' * fields, raw, 20 + i * size) for i in range(count)]


def main():
    current = (ROOT / REL).read_text()
    player = (ROOT / 'src/server/game/Entities/Player/Player.cpp').read_text()
    spell = (ROOT / 'src/server/game/Spells/Spell.cpp').read_text()
    links = dict(records(Path(__file__).with_name('SpellCharges.dbc'), 2))
    categories = {r[0]:r[1:] for r in records(Path(__file__).with_name('SpellChargesCategory.dbc'), 3)}
    assert 100 not in links and links[6178] == links[11578] == 9 and categories[9] == (2, 16000)
    assert 'ConsumeSpellCharge(spellInfo, spell);' in function(player, 'void Player::AddSpellAndCategoryCooldowns(')
    assert 'GetSpellCharges(spellInfo).Available == 0' in function(player, 'bool Player::HasSpellCooldown(')
    assert 'AddSpellAndCategoryCooldowns(m_spellInfo' in function(spell, 'void Spell::SendSpellCooldown(')
    assert 'SendSpellCooldown();' in spell
    assert 'SendSpellChargeState(spellInfo->Id);' in function(player, 'void Player::ConsumeSpellCharge(')
    cpp = r'''
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <type_traits>
#include <unordered_map>
#include "SpellChargeState.h"
using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;
constexpr int DAY=86400,IN_MILLISECONDS=1000,SPELLMOD_COOLDOWN=1,CHEAT_COOLDOWN=1,CHEAT_SPELLCHARGES=2;
uint64 clockMs=100000;
namespace GameTime { auto GetSystemTime() {return std::chrono::system_clock::time_point(Milliseconds(clockMs));} }
struct Config {
    bool enabled=true;std::string model="hero",realm="live";uint32 mask=0;
    template<class T> T GetOption(char const* key,T) {
        if constexpr(std::is_same_v<T,bool>) return enabled;
        else if constexpr(std::is_same_v<T,std::string>) return std::string(key)=="CoA.ClassModel"?model:realm;
        else return mask;
    }
} config;
auto sConfigMgr=&config;
struct SpellInfo {uint32 Id=0,SpellFamilyName=4,MaxCharges=0,ChargeRecoveryTime=0,ChargeRecoveryKey=0,ChargeCategoryId=0;bool IsDeprecatedForPlayers=false;};
struct ClientSpellCharge {uint32 Maximum,RecoveryMs,Category;};
std::unordered_map<uint32,ClientSpellCharge> const& ClientSpellCharges() {
    static std::unordered_map<uint32,ClientSpellCharge> values={DATA};return values;
}
uint32 ChargeRankRoot(uint32 id) {return id;}
bool IsCustomClassFamily(uint32 family) {return family>=18 && family<=38;}
CANDIDATE
struct Spell {};
struct Player;namespace AscensionFreePick {bool Applies(Player*){return true;}}
struct Player {
    bool HasAura(uint32)const{return false;}
    std::map<uint32,SpellChargeState> saved;
    bool cheatCooldown=false,cheatCharges=false;int32 modifier=0;unsigned packets=0;
    bool GetCommandStatus(int n) const {return n==CHEAT_COOLDOWN?cheatCooldown:cheatCharges;}
    void ApplySpellMod(uint32,int,int32& n,Spell*) {n+=modifier;}
    SpellChargeState GetSpellCharges(SpellInfo const* s) const {
        auto it=saved.find(s->ChargeRecoveryKey);
        auto state=it==saved.end()?SpellChargeState{s->MaxCharges,0,s->ChargeRecoveryTime}:it->second;
        state.Update(s->MaxCharges,clockMs);return state;
    }
    void StoreSpellCharges(SpellInfo const* s,SpellChargeState state) {saved[s->ChargeRecoveryKey]=state;}
    void SendSpellChargeState(uint32) {++packets;}
    void ConsumeSpellCharge(SpellInfo const*,Spell*);
};
struct Scripts {unsigned consumed=0;void OnPlayerSpellChargeConsumed(Player*,SpellInfo const*,Spell*,uint32,uint64){++consumed;}} scripts;
auto sScriptMgr=&scripts;
CONSUME
int main() {
    SpellInfo rank2;rank2.Id=6178;
    ApplyClientSpellCharges(&rank2);assert(rank2.MaxCharges==2&&rank2.ChargeRecoveryTime==16000&&rank2.ChargeRecoveryKey==100&&rank2.ChargeCategoryId==9);
    auto rank3=rank2;rank3.Id=11578;rank3.MaxCharges=0;ApplyClientSpellCharges(&rank3);
    assert(rank3.MaxCharges==2&&rank3.ChargeRecoveryKey==100);
    SpellInfo rank1;rank1.Id=100;ApplyClientSpellCharges(&rank1);assert(rank1.MaxCharges==0);
    Player p;Spell cast;
    p.ConsumeSpellCharge(&rank2,&cast);assert(p.GetSpellCharges(&rank2).Available==1&&p.packets==1);
    clockMs+=1000;p.ConsumeSpellCharge(&rank3,&cast);assert(p.GetSpellCharges(&rank2).Available==0&&p.packets==2);
    p.ConsumeSpellCharge(&rank3,&cast);assert(p.GetSpellCharges(&rank3).Available==0&&p.packets==2);
    Player restored;restored.saved=p.saved;
    clockMs=115999;assert(restored.GetSpellCharges(&rank3).Available==0);
    clockMs=116000;assert(restored.GetSpellCharges(&rank2).Available==1);
    clockMs=131999;assert(restored.GetSpellCharges(&rank3).Available==1);
    clockMs=132000;assert(restored.GetSpellCharges(&rank3).Available==2);
    restored.ConsumeSpellCharge(&rank3,&cast);assert(restored.GetSpellCharges(&rank2).Available==1);
    auto deadline=restored.GetSpellCharges(&rank2).NextRecovery;
    restored.ConsumeSpellCharge(&rank2,&cast);assert(restored.GetSpellCharges(&rank3).NextRecovery==deadline);
    Player cheat;cheat.cheatCooldown=true;cheat.ConsumeSpellCharge(&rank2,&cast);assert(cheat.saved.empty());
    cheat.cheatCooldown=false;cheat.cheatCharges=true;cheat.ConsumeSpellCharge(&rank3,&cast);assert(cheat.saved.empty());
    Player modified;modified.modifier=-8000;modified.ConsumeSpellCharge(&rank2,&cast);
    assert(modified.GetSpellCharges(&rank2).NextRecovery==clockMs+8000);
    std::cout<<"PASS actual ConsumeSpellCharge and SpellChargeState: shared rank pool, sequential16s, restore, exhaustion, cheat and modifier boundaries\n";
}
'''
    data = ','.join('{%d,{%d,%d,%d}}' % (sid,*categories[cat],cat) for sid,cat in links.items())
    cpp = cpp.replace('DATA',data)
    cpp = cpp.replace('CANDIDATE','void ApplyClientSpellCharges(SpellInfo* s){if(s->Id==6178||s->Id==11578){s->MaxCharges=2;s->ChargeRecoveryTime=16000;s->ChargeRecoveryKey=100;s->ChargeCategoryId=9;}}').replace('CONSUME',function(player,'void Player::ConsumeSpellCharge('))
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp);(p/'test.cpp').write_text(cpp)
        subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-I'+str(ROOT/'src/server/game/Spells'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
        subprocess.run([str(p/'test')],check=True)
    print('Metadata validated separately by current refresh fixture; native ConsumeSpellCharge and SpellChargeState; mocked persistence/config/clock/packets, actual data tables. Dispatcher and exhaustion checks source-traced. No gameplay.')


if __name__=='__main__':
    main()
