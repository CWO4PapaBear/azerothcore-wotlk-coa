from pathlib import Path
import json,os,runpy,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text())
for id,amount in [(30672,1),(30673,2),(30674,3)]:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==333 and r[80]+1==amount
 assert r[72]==0 and r[96]==0
r=records['957339']['fields'];assert r[71]==6 and r[95]==10 and r[110]==127 and r[80]-2**32+1==-20
runpy.run_path(str(Path(__file__).with_name('lifecycle.py')),run_name='__main__')
runpy.run_path(str(Path(__file__).with_name('hit')/'run.py'),run_name='__main__')
native=(root/'src/server/game/Combat/ThreatManager.cpp').read_text();effect=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
functions='\n'.join(extract(native,k) for k in ['float ThreatManager::CalculateModifiedThreat(','void ThreatManager::UpdateMySpellSchoolModifiers('])+'\n'+extract(effect,'void AuraEffect::HandleModThreat(')
code=Path(__file__).with_name('threat.cpp').read_text().replace('@FUNCTIONS@',functions)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS ElementalPrecision allnative3ranks1/2/3ppmelee/ranged/spell hit and no lower-rank threat; shared single capstone lifecycle and actual-20%all-school aura; full native threat aura update/cache and CalculateModifiedThreat all7schools/hybrid/direct/heal base threats/nullspell, remove/independent positiveaura/cache invalidation/zero/nonplayer controls. Aura aggregation/storage and final AddThreat transport adapted, same-group native aggregation checked separately.')
