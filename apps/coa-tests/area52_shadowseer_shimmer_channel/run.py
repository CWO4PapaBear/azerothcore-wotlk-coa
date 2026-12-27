
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Spells/Spell.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=s.index('    //Prevent casting at cast another spell (ServerSide check)');guard=s[a:s.index('    LoadScripts();',a)]
a=s.index('    if (info->HasAttribute(SPELL_ATTR4_ALLOW_CAST_WHILE_CASTING))');b=s.index('\n\n',a);constructor=s[a:b]
data=json.loads((Path(os.environ['SHADOWSEER_SCOPE'])/'dependency-records.json').read_text())['760216']['fields'];attr=int(re.search(r'SPELL_ATTR4_ALLOW_CAST_WHILE_CASTING\s*=\s*(0x[0-9a-fA-F]+)',defs)[1],16);assert data[8]&attr
code=r"""
#include <cassert>
#include <cstdint>
#include <initializer_list>
using uint32=unsigned;using TriggerCastFlags=unsigned;constexpr unsigned SPELL_ATTR4_ALLOW_CAST_WHILE_CASTING=@ATTR@,TRIGGERED_IGNORE_CAST_IN_PROGRESS=1,TRIGGERED_CAST_DIRECTLY=2,CURRENT_CHANNELED_SPELL=0,SPELL_FAILED_SPELL_IN_PROGRESS=1,SPELL_CAST_OK=0;
struct SpellInfo{unsigned Id=760216,attrs=@RAW@;bool HasAttribute(unsigned v)const{return attrs&v;}};
struct Unit{bool player=true,active=true,channel=false,generic=false;Unit*ToPlayer(){return player?this:nullptr;}bool CanCastDuringChannel(SpellInfo const*){return false;}bool IsNonMeleeSpellCast(bool,bool,bool,bool){return channel||generic;}void*GetCurrentSpell(unsigned){return channel?this:nullptr;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}
struct Spell{Unit*m_caster;SpellInfo const*m_spellInfo;unsigned _triggeredCastFlags=0,m_cast_count=1;int sent=0,finished=0;bool HasTriggeredCastFlag(unsigned v){return _triggeredCastFlags&v;}void SendCastResult(unsigned v){sent=v;}void finish(bool){++finished;}unsigned Prepare(){auto*info=m_spellInfo;
@CONSTRUCTOR@
@GUARD@
return SPELL_CAST_OK;}};
int main(){Unit unit;SpellInfo info;
 for(bool channel:{false,true})for(bool generic:{false,true}){unit.channel=channel;unit.generic=generic;Spell spell{&unit,&info};auto result=spell.Prepare();assert(result==(channel?SPELL_FAILED_SPELL_IN_PROGRESS:SPELL_CAST_OK));assert(spell.finished==(channel?1:0));assert(spell.HasTriggeredCastFlag(TRIGGERED_IGNORE_CAST_IN_PROGRESS));}
 unit.channel=true;unit.generic=false;unit.active=false;Spell legacy{&unit,&info};assert(legacy.Prepare()==SPELL_CAST_OK);unit.active=true;unit.player=false;Spell npc{&unit,&info};assert(npc.Prepare()==SPELL_CAST_OK);unit.player=true;info.Id=99999;Spell unrelated{&unit,&info};assert(unrelated.Prepare()==SPELL_CAST_OK);info.attrs=0;Spell ordinary{&unit,&info};assert(ordinary.Prepare()==SPELL_FAILED_SPELL_IN_PROGRESS);
}
""".replace('@ATTR@',str(attr)).replace('@RAW@',str(data[8])).replace('@CONSTRUCTOR@',constructor).replace('@GUARD@',guard)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Spell constructor triggered-flag branch and complete prepare in-progress gate: Shimmer blocks active channel before scripts/cost/effects, permits ordinary casting, legacy/nonplayer/unrelated and ordinary-cast controls preserved. Channel container and error packet/finish transport adapted.')
