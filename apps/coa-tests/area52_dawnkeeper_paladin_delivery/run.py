from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_paladin.cpp').read_text();lay=block(s,'class spell_pal_lay_on_hands :');immune=block(s,'class spell_pal_immunities :');records=json.loads((scope/'dependency-records.json').read_text())
ids=[int(i) for i,r in records.items() if r['name']=='Lay on Hands' and r['fields'][71]==136]
assert ids and all(records[str(i)]['fields'][110]==1 for i in ids)
code=Path(__file__).with_name('harness.cpp').read_text()
code=code.replace('@LAY@','\n'.join(block(lay,k) for k in ['bool UsesCasterHealth(','void HandleCasterHealthHeal(','SpellCastResult CheckCast(','void HandleScript('])).replace('@IMMUNE@','\n'.join(block(immune,k) for k in ['SpellCastResult CheckCast(','void TriggerDebuffs(']))
code=code.replace('@CASES@',','.join('{'+str(i)+','+str(records[str(i)]['fields'][80]+1)+'}' for i in ids))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Lay on Hands caster-health OnHit, CheckCast and post-hit Forbearance for every captured HEAL_PCT rank, self/other recipient, outgoing/incoming modifier transport, invalid hit/dead target and all immunity lockouts; native Divine Shield CheckCast/TriggerDebuffs self fallback and explicit-target controls. Generic heal dispatch/log/absorb are covered separately; actual aura immunity consumer is a separate gate.')
