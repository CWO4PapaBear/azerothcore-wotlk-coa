from pathlib import Path
import json,os,runpy,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
for mechanic in [9,26]:runpy.run_path(str(Path(__file__).with_name('mechanic-'+str(mechanic)+'.py')),run_name='__main__')
records=json.loads((scope/'dependency-records.json').read_text());r=records['854748']['fields'];assert r[71:73]==[6,6] and r[95:97]==[77,77] and r[110:112]==[9,26]
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])};duration=durations[r[40]];assert duration>0
source=(root/'src/server/game/Spells/Spell.cpp').read_text();a=source.index('    if (Player* player = m_caster->ToPlayer(); AscensionFreePick::Applies(player) &&\n        player->MatchesSpellInteraction(m_spellInfo->Id, 12472))');b=source.index(';',source.index('player->CastSpell(player, 854748, true)',a))+1;dispatch=source[a:b]
code=r'''#include <cassert>
struct Unit{bool player=true,area=true,replacement=false;unsigned calls=0;Unit*ToPlayer(){return player?this:nullptr;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacement&&id==900001&&root==12472);}void CastSpell(Unit*target,unsigned id,bool triggered){assert(target==this&&id==854748&&triggered);++calls;}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct SpellInfo{unsigned Id=12472;};struct Spell{Unit*m_caster;SpellInfo const*m_spellInfo;void Completed(){@DISPATCH@}};
int main(){Unit p;SpellInfo info;Spell spell{&p,&info};spell.Completed();assert(p.calls==1);spell.Completed();assert(p.calls==2);info.Id=900001;spell.Completed();assert(p.calls==2);p.replacement=true;spell.Completed();assert(p.calls==3);p.replacement=false;info.Id=12472;p.area=false;spell.Completed();assert(p.calls==3);p.area=true;p.player=false;spell.Completed();assert(p.calls==3);}
'''.replace('@DISPATCH@',dispatch)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native IcyVeins completion dispatch ->854748: original/authorizedreplacement, repeatrefresh, wrongspell/othermode/nonplayer guards; both exactnative descriptor masks and full immunity apply/remove/reapply/independent source bookkeeping for Silence9/Interrupt26. Helperduration'+str(duration)+'ms data; native timer boundary checked separately. Failedcast/Spell::cast outer path and incoming immunity packet/transport source-traced, not fullgameplay.')
