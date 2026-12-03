from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();scope=s[s.index('class Area52DruidControlContracts'):];a=scope.index('void OnLoadSpellCustomAttr(');b=scope.index('{',a)+1;n=1
while n:n+=(scope[b]=='{')-(scope[b]=='}');b+=1
method=scope[a:b].replace(' override','')
code=r'''
#include <cassert>
#include <cstdint>
#include "Area52StewardSpellLevels.h"
using uint32=std::uint32_t;
constexpr int SPELL_ATTR7_NO_ATTACK_MISS=1,SPELL_ATTR4_NO_CAST_LOG=2;
struct SpellInfo{uint32 Id=0,BaseLevel=0,SpellLevel=0,AttributesEx7=0,AttributesEx4=0;};
namespace Area52MysticRealm{bool realm=true;bool UsesFreePickEngine(){return realm;}}
namespace AscensionFreePick{bool active=false;bool Enabled(){return active;}}
void ApplyArea52StewardTalentContract(SpellInfo*){}
struct Hook{@METHOD@};
int main(){Hook hook;SpellInfo seventh{955028,80,80},eighth{955029,77,77},other{955027,75,75};
 hook.OnLoadSpellCustomAttr(&seventh);hook.OnLoadSpellCustomAttr(&eighth);hook.OnLoadSpellCustomAttr(&other);assert(seventh.BaseLevel==77&&seventh.SpellLevel==77);assert(eighth.BaseLevel==80&&eighth.SpellLevel==80);assert(other.BaseLevel==75&&other.SpellLevel==75);
 AscensionFreePick::active=true;hook.OnLoadSpellCustomAttr(&seventh);hook.OnLoadSpellCustomAttr(&eighth);assert(seventh.SpellLevel==77&&eighth.SpellLevel==80);
 Area52MysticRealm::realm=false;AscensionFreePick::active=false;SpellInfo isolated{955028,80,80};hook.OnLoadSpellCustomAttr(&isolated);assert(isolated.BaseLevel==80&&isolated.SpellLevel==80);
 assert(Area52StewardSpellLevels::RequiredLevel(955028,80)==77);assert(Area52StewardSpellLevels::RequiredLevel(955029,77)==80);assert(Area52StewardSpellLevels::RequiredLevel(955027,75)==75);
}
'''.replace('@METHOD@',method)
f=(root/'src/server/coa/AscensionFreePick.cpp').read_text();assert 'Area52StewardSpellLevels::RequiredLevel(levelSpell,' in f
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual startup callback+level helper: rank7=77/rank8=80 before FreePick readiness, repeat reload, othermode unchanged, rawclient-priority overridden. Other callback contracts and config object adapter separate; actual perlevel learn tested by ability-login.')
