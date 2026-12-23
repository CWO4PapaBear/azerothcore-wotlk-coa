from pathlib import Path
import json,os,subprocess,tempfile,runpy
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text())
for id,stat,crit in [(11232,4,1),(12500,7,2),(12501,10,3)]:
 r=records[str(id)]['fields'];assert r[95]==137 and r[110]==3 and r[80]+1==stat
 assert r[96]==71 and r[111]==126 and r[81]+1==crit
r=records['12501']['fields'];assert r[97]==108 and r[112]==21 and r[82]-2**32+1==-100
for id in [86397,86401,1436397,1436401]:
 r=records[str(id)]['fields'];assert r[208]==3 and r[211]&131072
 assert r[206]==(500 if id==86397 else 0)
source=(root/'src/server/game/Spells/Spell.cpp').read_text()
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTION@',extract(source,'void Spell::TriggerGlobalCooldown('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
runpy.run_path(str(Path(__file__).with_name('duration.py')),run_name='__main__')
print('PASS ArcaneMind native rank stat/crit/GCD records; full TriggerGlobalCooldown rank3 AlterTime zero vs lower/no ranks ordinary floor; authorized replacement, othermode, unrelated, nonplayer, normal clamp, script/haste and cooldown transport controls. Duration uses full native CalcSpellDuration. ApplySpellMod services adapted; target predicate and stat/crit consumers verified separately.')
