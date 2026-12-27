from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mage=block((root/'src/server/coa/AscensionDummyFixMage.cpp').read_text(),'class spell_dummyfix_mage_growing_light');pal=block((root/'src/server/scripts/Spells/spell_paladin.cpp').read_text(),'class spell_pal_infusion_of_light')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@GROWING@','\n'.join(block(mage,k) for k in ['bool CheckProc(','void HandleProc('])).replace('@DAWNING@',block(pal,'void HandleDawningLight('))
records=json.loads((scope/'dependency-records.json').read_text());assert records['81520']['fields'][212]==3 and records['81520']['fields'][80]+1==8 and records['986035']['fields'][49]==3
setup=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,id,rank=map(int,line.split())
 if first in [635,19750,20473,25914,25912]:setup.append(f'manager.roots[{id}]={first};')
code=code.replace('@ROOTS@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact Growing Light CheckProc/HandleProc and Dawning AfterEffectProc: current HL/FoL ranks, owned Beacon, actor/periodic/zero/wrongspell controls,3injured allies/8yards/dead/LOS/totem/hostile/anchor exclusions,20% resolved heal and effective threat; Dawn critical HolyShock heal+damage,rank2/Infusion/incompatible/realm controls. Map/cast/aura storage adapters; full native delivery, stack timing and moving-cast lifecycle separate.')
