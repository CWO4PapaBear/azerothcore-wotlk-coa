from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());cases=[]
for e in rows:
 for x in e['chain']:
  r=x['data']['record']
  if r[41] not in (0,1,3):continue
  assert r[41]==0 or r[204]==0
  cases.append('{'+str(r[0])+','+str(r[41])+','+str(r[42]+20*r[204])+'}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CHECK@',method((root/'src/server/game/Spells/Spell.cpp').read_text(),'SpellCastResult Spell::CheckPower(')).replace('@CASES@',','.join(cases)).replace('@COUNT@',str(len(cases)))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native CheckPower149actual mana/energy/rage rank inputs: exact-resource availability, one-unit-short rejection, zero-cost admission, otherpower independence. Rune-cost2abilities excluded for their dedicated engine; basecost versus modifiers covered separately.')
