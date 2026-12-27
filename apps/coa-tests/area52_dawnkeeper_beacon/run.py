from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
pal=block((root/'src/server/scripts/Spells/spell_paladin.cpp').read_text(),'class spell_pal_light_s_beacon :')
methods='\n'.join(block(pal,k) for k in ['bool CheckProc(','void HandleProc(']);setup=[]
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):setup.append('manager.rows['+str(id)+']={'+str(id)+','+str(first)+'};')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@',methods).replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Beacon CheckProc/HandleProc: all captured HL/FoL ranks and other direct heal families; before-recipient healing basis, relative Growing20/40/60%stack increments, foreignstack isolation, own/foreign Beacon, direct-anchor/outsider/zero/periodic/copied-recursion controls and legacy routing. World/HealInfo/cast storage adapted; linked area aura/delivery/lifecycle separate.')
