from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent;r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())
s=(ROOT/'src/server/game/Spells/SpellInfoCorrections.cpp').read_text()
body=s.split('ApplySpellFix({ 19485, 19487, 19488, 19489, 19490 }, [](SpellInfo* spellInfo)',1)[1].split('\n    });',1)[0]+'}'
stub=r'''
#include <cassert>
using uint32=unsigned;using int32=int;using SpellImplicitTargetInfo=int;
enum{EFFECT_0=0,EFFECT_1=1,SPELL_EFFECT_APPLY_AURA=6,TARGET_UNIT_CASTER=1,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELLMOD_DURATION=1,IN_MILLISECONDS=1000};
struct flag96{unsigned a[3];flag96(unsigned x=0,unsigned y=0,unsigned z=0):a{x,y,z}{}unsigned& operator[](int i){return a[i];}};
struct Effect{flag96 SpellClassMask;int Effect=0,TargetA=0,ApplyAuraName=0,MiscValue=0,BasePoints=0,DieSides=1;int CalcValue(){return BasePoints+DieSides;}};
struct SpellInfo{unsigned Id;::Effect Effects[3];};
'''
cases=[]
for rank,sid in enumerate([19485,19487,19488],1):
 d=r[str(sid)];assert d['Effect[1]']==0
 cases.append('{SpellInfo s{'+str(sid)+'};s.Effects[0].BasePoints='+str(d['EffectBasePoints[0]'])+';Fix(&s);assert(s.Effects[1].Effect==6&&s.Effects[1].ApplyAuraName==107&&s.Effects[1].MiscValue==1);assert(s.Effects[1].CalcValue()=='+str(rank*1000)+');assert(s.Effects[1].SpellClassMask[0]==131072&&s.Effects[1].SpellClassMask[1]==0&&s.Effects[1].SpellClassMask[2]==0);}')
cases+=['{SpellInfo s{19485};s.Effects[0].BasePoints=5;Fix(&s);assert(s.Effects[1].Effect==0);}','{SpellInfo s{19490};s.Effects[0].BasePoints=29;Fix(&s);assert(s.Effects[1].Effect==0);}']
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+'void Fix(SpellInfo* spellInfo)'+body+'int main(){'+''.join(cases)+'}')
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS actual Mortal Shots correction: retained missing-slot baseline, Area52 ranks grant 1000/2000/3000ms Aimed Shot-only duration modifier, stock five-rank layouts unchanged. Native duration application and replacement inheritance are separate gates.')
