from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def methods(file,cls):
 s=block((root/file).read_text(),'class '+cls)
 return '\n'.join(block(s,k) for k in ['bool CheckProc(','void HandleProc('])
r=json.loads((scope/'dependency-records.json').read_text());hot=r['54203']['fields'];duration=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',duration);durations={x[0]:x for x in struct.iter_unpack('<4i',duration[20:20+n*z])};ticks=durations[hot[40]][1]//hot[98];assert durations[hot[40]][1]==9000 and ticks==3
for ids,slot in [([47509,47511,47515],0),([53501,53502,53503],1)]:
 assert [r[str(i)]['fields'][80+slot]+1 for i in ids]==[8,14,20]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@AEGIS@',methods('src/server/scripts/Spells/spell_priest.cpp','spell_pri_divine_aegis')).replace('@SHEATH@',methods('src/server/scripts/Spells/spell_paladin.cpp','spell_pal_sheath_of_light'))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Aegis/Sheath CheckProc+HandleProc: all three 8/14/20 ranks, single/area, 0/partial/full overheal, 10% health cap, own/foreign shields, null/foreign/nonHoly/noncritical/periodic controls, 9sec/3tick payload and legacy paths. Native cast/absorb/tick delivery and talent restoration are separate gates; world and casts adapted.')
