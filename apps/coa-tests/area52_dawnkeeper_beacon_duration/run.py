from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
r=json.loads((scope/'dependency-records.json').read_text())['977990']['fields'];assert r[72]==177 and r[111]==53563;amount=r[81]+r[75];assert amount==30000
code=Path(__file__).with_name('harness.cpp').read_text().replace('@EFFECT@',block((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectAscensionModifyAuraDuration(')).replace('@AMOUNT@',str(amount))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native duration177: Growing adds actual30sec only to ownedBeacon; own/foreign coexist, ownmissing/foreignonly, repeated extension, mode/target/misc, negative-expiry controls. Other IDs and legacy foreignfallback retained, existing270663 restriction retained. Aura lookup/rank map and storage adapters; actual linked-aura lifecycle separate.')
