from pathlib import Path
import json,os,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
pet=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text();auras=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();native=block(pet,'void Pet::_SaveAuras(')+'\n'+block(pet,'void Pet::_LoadAuras(')+'\n'+block(auras,'bool Aura::CanBeSaved() const')
records=json.loads((T/'dependency-records.json').read_text());ids=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];cases=[]
for id in ids:
 f=records[str(id)]['fields']
 if not any(f[95:98]):continue
 cases.append('Record('+str(id)+','+str(bool(f[4]&64)).lower()+','+str(bool(f[5]&(4|64))).lower()+','+str(f[36])+');')
assert cases
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS whole native PetSaveAuras/LoadAuras and AuraCanBeSaved: frozen recursivepet passive/channel/charge metadata, signedamount/baseamount/masks/stacks/duration/charges/selfcasterGUID serialization->restoration, permanent-positive and timed positives, negativeofflineexpiry boundary, hidden/map/transform/petderived/short/aura-recreation rejects, SoulLink ownerdemon rebind controls. SQL/flag lookup/rankselection/aura creation and packets are adapters; owner-level stat recalculation/acquisition separate. No livewrites.')
