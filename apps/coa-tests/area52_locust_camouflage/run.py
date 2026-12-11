from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent;r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())
s=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text()
body='    bool const camouflage ='+s.split('    bool const camouflage =',1)[1].split('    if (AscensionFreePick::Enabled())',1)[0]
fix=(ROOT/'src/server/game/Spells/SpellInfoCorrections.cpp').read_text().split('ApplySpellFix({ 13975, 14062, 14063, 975907 }, [](SpellInfo* spellInfo)',1)[1].split('\n    });',1)[0]+'}'
stub=r'''
#include <cassert>
using uint32=unsigned;using SpellEffIndex=int;using SpellImplicitTargetInfo=int;
enum{EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_EFFECT_APPLY_AURA=6,TARGET_UNIT_CASTER=1,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELLMOD_EFFECT2=12,SPELLMOD_COOLDOWN=11};
struct flag96{unsigned a,b,c;flag96(unsigned x=0,unsigned y=0,unsigned z=0):a(x),b(y),c(z){}};
struct Effect{int Effect=0,TargetA=0,ApplyAuraName=0,MiscValue=0,BasePoints=0,DieSides=1;flag96 SpellClassMask;};struct SpellInfo{unsigned Id;::Effect Effects[3];};
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}} mgr;Manager* sSpellMgr=&mgr;
struct Modifier{unsigned spellId;int op;};
bool Match(unsigned Id,Modifier* mod){
'''
tests='int main(){'
for sid in (13975,14062,14063,975907):
 slot=1 if sid==975907 else 2;bp=r[str(sid)]['EffectBasePoints[0]']
 tests+=f'{{SpellInfo s{{{sid}}};s.Effects[0].BasePoints={bp};Fix(&s);assert(s.Effects[{slot}].MiscValue==12&&s.Effects[{slot}].BasePoints=={bp});Modifier m{{{sid},12}};for(unsigned id:{{5215u,6783u,9913u}})assert(Match(id,&m));assert(!Match(1784,&m)&&!Match(3044,&m));AscensionFreePick::enabled=false;assert(!Match(5215,&m));AscensionFreePick::enabled=true;m.op=11;assert(Match(5215,&m));}}'
tests+='}'
assert r['975907']['SpellFamilyName']!=r['5215']['SpellFamilyName']
assert r['1784']['EffectApplyAuraName[2]']==33 and r['5215']['EffectApplyAuraName[1]']==33
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text('#include <initializer_list>\n'+stub+body+'return false;}void Fix(SpellInfo* spellInfo)'+fix+tests)
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native Camouflage metadata/routing fragments: baseline Prowl family/slot mismatch, talent5/10/15 and ME5 copyable amount, all Prowl ranks, cooldown route, unrelated spells and realm isolation. Full movement recomputation and ownership lifecycle remain separate gates.')

