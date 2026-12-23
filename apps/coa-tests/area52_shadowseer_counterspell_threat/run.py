from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
rows=[line.split('\t') for line in (scope/'sql/threat.tsv').read_text().splitlines()];row=next(r for r in rows if r[0]=='2139');assert list(map(float,row[1:]))==[180,1,0]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTION@',block((root/'src/server/game/Spells/Spell.cpp').read_text(),'void Spell::HandleThreatSpells('))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual captured Counterspell flat180/pct1/AP0 row through whole native HandleThreatSpells; landed living threatlist vs missed/missing/player/no-target/no-threat/suppress flags, correctoriginalcaster, noAP scaling, multiplier-not-double-applied flag, positiveassist branch baseline. LocalLevelScaling/ThreatMgr storage/hit results adapted; no full threatlist AI gameplay.')
