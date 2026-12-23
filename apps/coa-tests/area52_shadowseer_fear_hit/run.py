from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
a=s.index('    if (spellInfo->Id == 15487 && AscensionFreePick::Applies(ToPlayer()))') if '    if (spellInfo->Id == 15487 && AscensionFreePick::Applies(ToPlayer()))' in s else s.index('    if (AscensionFreePick::Applies(ToPlayer()) &&\n        (spellInfo->Id == 15487')
b=s.index('return SPELL_MISS_NONE;',a)+len('return SPELL_MISS_NONE;');predicate=s[a:b]
code=r'''
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;constexpr int SPELL_MISS_NONE=0,UNDECIDED=99;
struct Player{bool active=true;};namespace AscensionFreePick{bool Applies(Player* p){return p&&p->active;}}
struct SpellInfo{uint32 Id;};struct Unit{Player* player;Player* ToPlayer(){return player;}int Rule(SpellInfo const* spellInfo){
@PREDICATE@
    return UNDECIDED;
}};
int main(){Player p;Unit u{&p};for(uint32 id:{5782u,6213u,6215u,118u,12824u,12825u,12826u,2139u,15487u}){SpellInfo info{id};int result=u.Rule(&info);std::printf("spell%u native cannot-miss branch=%d expected0\n",id,result);if(result!=SPELL_MISS_NONE)return 1;p.active=false;assert(u.Rule(&info)==UNDECIDED);p.active=true;}SpellInfo unrelated{116};assert(u.Rule(&unrelated)==UNDECIDED);u.player=nullptr;SpellInfo selected{118};assert(u.Rule(&selected)==UNDECIDED);}
'''.replace('@PREDICATE@',predicate)
assert s.index('SpellMissInfo Unit::MagicSpellHitResult(')<a
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS extracted actual native MagicSpellHitResult cannot-miss branch: selected5 controls plus existing Silence; othermode/nonplayer/unrelated unchanged. Outer immunity/deflect and full hit-roll engine are source-traced separately, not simulated here.')
