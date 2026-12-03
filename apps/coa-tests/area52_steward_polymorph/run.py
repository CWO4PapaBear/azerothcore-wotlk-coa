from pathlib import Path
import subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3]
def block(s,mark):
 a=s.index(mark);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text()
enums=block(defs,'enum DiminishingGroup')+';\n'+block(defs,'enum SpellFamilyNames')+';'
code=r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
using uint32=std::uint32_t;using int32=std::int32_t;constexpr int IN_MILLISECONDS=1000;
@ENUMS@
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}}
struct SpellInfo{uint32 Id=0,SpellFamilyName=SPELLFAMILY_MAGE;uint32 SpellFamilyFlags[3]={};};
@LIMITED@
@CAP@
int main(){
 for(uint32 spell:{118u,12824u,12825u,12826u}){SpellInfo info;info.Id=spell;int cap=GetDiminishingReturnsLimitDuration(DIMINISHING_DISORIENT,&info);std::printf("Polymorph%u PvPcap=%d expected8000\n",spell,cap);if(cap!=8000)return 1;assert(GetDiminishingReturnsLimitDuration(DIMINISHING_NONE,&info)==0);AscensionFreePick::enabled=false;assert(GetDiminishingReturnsLimitDuration(DIMINISHING_DISORIENT,&info)==10000);AscensionFreePick::enabled=true;}
 SpellInfo other;other.Id=999;assert(GetDiminishingReturnsLimitDuration(DIMINISHING_DISORIENT,&other)==10000);
}
'''.replace('@ENUMS@',enums).replace('@LIMITED@',block(s,'bool IsDiminishingReturnsGroupDurationLimited(')).replace('@CAP@',block(s,'int32 GetDiminishingReturnsLimitDuration('))
code=code.replace('#include <cstdio>','#include <cstdio>\n#include <initializer_list>')
assert 'GetDiminishingReturnsLimitDuration(m_diminishGroup, aurSpellInfo)' in (root/'src/server/game/Spells/Spell.cpp').read_text()
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native group-limit and duration-cap functions: four Polymorph ranks8seconds, nonlimited group0, othermode/unrelated spell10seconds. Actual target classification, diminishing stacks, transformation and break/regen remain separate.')
