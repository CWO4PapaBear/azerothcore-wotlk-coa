from pathlib import Path
import subprocess,tempfile,json,os,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@','\n'.join(block(s,k) for k in ['bool WorldObjectSpellTargetCheck::operator()','bool WorldObjectSpellAreaTargetCheck::operator()']))
r=json.loads((scope/'dependency-records.json').read_text());raw=(scope/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);radii={struct.unpack_from('<I',raw,20+i*z)[0]:struct.unpack_from('<f',raw,24+i*z)[0] for i in range(n)}
assert r['8146']['fields'][89:92]==[33]*3
cases=[]
for id in [8146,15237,23455,596]:
 f=r[str(id)]['fields'];cases.append(str(radii[f[92]])+'f')
code=code.replace('@RADII@',','.join(x.replace('.0f','.f') for x in cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native area-range and shared spell-target predicates with current Tremor/HolyNova/Prayer radii: party/raid/ally/enemy selection, outsider/guardian/totem/friendly-fire/invalid target, exact radius boundary, 3D distance and conditions. Grid enumeration, spatial math and creature immune flags are deterministic adapters; spell descriptor-to-selection mapping and maximum-target/script sorting gates remain separate.')
