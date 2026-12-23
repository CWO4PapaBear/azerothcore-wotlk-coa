from pathlib import Path
import os,json,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
th=(R/'src/server/game/Combat/ThreatManager.cpp').read_text();ef=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();native=block(th,'void ThreatManager::AddThreat(')+'\n'+block(th,'void ThreatReference::AddThreat(')+'\n'+block(ef,'void Spell::EffectThreat(')
r=json.loads((T/'dependency-records.json').read_text());ids=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];calls=[]
for id in ids:
 f=r[str(id)]['fields']
 if r[str(id)]['name'] not in ['Torment','Suffering','Soothing Kiss']:continue
 assert f[71]==63;amount=(f[80]^0x80000000)-0x80000000+f[74];calls.append('Run('+str(id)+','+str(amount)+');')
assert len(calls)==21
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(calls))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS all21 actualTorment/Suffering/SoothingKiss EffectThreat->wholeThreatManagerAddThreat->ThreatReferenceAddThreat: realflatvalue/ignoremodifier contract, fresh/existing reference, repeatedpositive/negativezeroclamp, unrelatedactor, noThreatListcombatonly, noThreatattrs/combatfailure, suppressed-resume, positive30percentredirection. Hostility/combat registration, heap/AI client notification, level scaling and unrelated modifiers adapted; source engine arithmetic/dispatch executed.')
