from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for key,record in records.items():
 r=record['fields']
 for slot,effect in enumerate(r[71:74]):
  if effect not in [10,67,136]:continue
  assert r[21]!=15 and r[208]!=15 and int(key) not in [33778,45064]
  value=r[80+slot]+r[74+slot];value=value-2**32 if value>=2**31 else value;assert value>=0
  cases.append('Check('+key+','+str(slot)+','+str(effect)+','+str(value)+','+str(r[208])+',{'+','.join(str(x)+'u' for x in r[209:212])+'},'+str(r[225])+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTIONS@','\n'.join(block(source,k) for k in ['void Spell::EffectHeal(','void Spell::EffectHealPct(','void Spell::EffectHealMaxHealth('])).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS'+str(len(cases))+' current direct/pct/max-health heal effect records through whole native EffectHeal/EffectHealPct/EffectHealMaxHealth; original caster ownership, before-recipient basis, outgoing->incoming order, self/ally and null/dead/negative/wrongmode/missingoriginalcaster controls. BonusDone/BonusTaken transports deterministic; their native coefficient/school/crit consumers separately exercised. Final Spell hit heal absorb/log/proc distribution remains separate.')
