from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent;r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())
contracts=[
 ([34948,34949,834949],0,[75,56641,3044,19434,2643,53209,53351]),
 ([53620,53621,53622],0,[56641]),
 ([13975,14062,14063],0,[1784]),
 ([19485,19487,19488],0,[56641,3044,19434,2643,53209,53351]),
 ([34494,34496,834494],1,[56641,3044]),
 ([14113,14114,14115,14116,14117],0,[2818]),
 ([14113,14114,14115,14116,14117],1,[8680]),
 ([16513,16514,16515],0,[8680,13218,32645]),
 ([16513,16514,16515],1,[2818]),
 ([16513,16514,16515],2,[2818]),
 ([14128,14132,14135],0,[1752,8680,13218]),
 ([34455,34459,34460],2,[3044,56641]),
 ([34485,34486,34487],1,[56641,19434,2643,53209,53351]),
 ([19507,19508,19509],0,[75,56641,3044,19434,2643,53209,53351]),
 ([30902,30903,30904],2,[703,1943]),
 ([53241,53243,53244,53245,53246],1,[19434,3044,56641,2643,53209,954587,53351])]
s=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text()
native='bool IsAffected('+s.split('bool SpellInfo::IsAffected(',1)[1].split('\nuint8 SpellInfo::CalcMaxAuraStacks',1)[0]
stub=r'''
#include <cstdio>
using uint32=unsigned;
struct flag96{uint32 a,b,c;explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const& f)const{return {a&f.a,b&f.b,c&f.c};}};
struct SpellInfo{uint32 SpellFamilyName;flag96 SpellFamilyFlags;
'''
cases=[]
for talents,effect,targets in contracts:
 for sid in talents:
  d=r[str(sid)];assert d[f'Effect[{effect}]']==6 and d[f'EffectApplyAuraName[{effect}]'] in (107,108,112)
  masks=','.join(str(d[f'EffectSpellClassMask[{effect*3+i}]']) for i in range(3))
  for target in targets:
   t=r[str(target)];flags=','.join(str(t[f'SpellFamilyFlags[{i}]']) for i in range(3))
   cases.append('if(!SpellInfo{'+str(t['SpellFamilyName'])+',{'+flags+'}}.IsAffected('+str(d['SpellFamilyName'])+',{'+masks+'})){std::printf("missing '+str(sid)+' effect'+str(effect)+' -> '+str(target)+'\\n");++failed;}')
for talents,effect,targets in contracts:
 for sid in talents:
  d=r[str(sid)];masks=','.join(str(d[f'EffectSpellClassMask[{effect*3+i}]']) for i in range(3))
  for target in ([5176,1752] if d['SpellFamilyName']==9 else [5176,56641]):
   t=r[str(target)];flags=','.join(str(t[f'SpellFamilyFlags[{i}]']) for i in range(3))
   cases.append('if(SpellInfo{'+str(t['SpellFamilyName'])+',{'+flags+'}}.IsAffected('+str(d['SpellFamilyName'])+',{'+masks+'})){++failed;}')
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+native+'};int main(){int failed=0;'+''.join(cases)+'return failed?1:0;}')
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS',len(cases),'native named-spell modifier matches across selected talent ranks and enchants. This verifies routing only; formulas, rank lifecycle and runtime dispatcher are separate gates.')
