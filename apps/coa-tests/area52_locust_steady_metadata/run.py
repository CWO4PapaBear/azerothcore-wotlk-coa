from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent
r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())['53220']
assert r['EffectSpellClassMask[2]']==1 and r['EffectSpellClassMask[5]']==0
s=(ROOT/'src/server/game/Spells/SpellInfoCorrections.cpp').read_text()
body=s.split('ApplySpellFix({ 53220 }, [](SpellInfo* spellInfo)',1)[1].split('\n    });',1)[0]+'}'
stub=r'''
#include <cassert>
struct flag96 { unsigned a,b,c; flag96(unsigned x=0,unsigned y=0,unsigned z=0):a(x),b(y),c(z){} bool operator==(flag96 const&)const=default;};
using SpellImplicitTargetInfo=int;
enum{EFFECT_0,EFFECT_1,EFFECT_2,SPELL_EFFECT_APPLY_AURA=6,TARGET_UNIT_CASTER=1,SPELL_AURA_ADD_PCT_MODIFIER=108,SPELLMOD_IGNORE_ARMOR=13};
struct Effect {flag96 SpellClassMask;int Effect=0,TargetA=0,ApplyAuraName=0,MiscValue=0,BasePoints=0,DieSides=0;};
struct SpellInfo {::Effect Effects[3];unsigned ProcCharges=2;};
'''
tests=r'''
int main(){SpellInfo s;s.Effects[0].SpellClassMask={137216,0,1};s.Effects[1].SpellClassMask={137216,0,0};assert(!s.Effects[1].SpellClassMask.c);Fix(&s);assert(s.ProcCharges==1);assert(s.Effects[1].SpellClassMask==s.Effects[0].SpellClassMask);assert(s.Effects[2].SpellClassMask==s.Effects[0].SpellClassMask);assert(s.Effects[2].MiscValue==13&&s.Effects[2].ApplyAuraName==108&&s.Effects[2].Effect==6);assert(s.Effects[2].BasePoints+s.Effects[2].DieSides==0);SpellInfo stock;stock.Effects[0].SpellClassMask={1,0,0};Fix(&stock);assert(stock.ProcCharges==2);assert(stock.Effects[2].Effect==0&&stock.Effects[1].SpellClassMask==flag96());}
'''
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+'void Fix(SpellInfo* spellInfo)'+body+tests)
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS actual Improved Steady Shot correction: cost mask matches advertised damage mask including Chimera; armor scope matches, default armor amount is zero, unrelated layouts unchanged. Modifier application and charge lifecycle remain separate gates.')
