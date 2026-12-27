from pathlib import Path
import os,json,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text();h=(R/'src/server/game/Entities/Pet/PetDefines.h').read_text();ch=(R/'src/server/game/Entities/Unit/CharmInfo.h').read_text()
native='\n'.join(block(p,'void Pet::'+name+'(') for name in ['_SaveSpells','_LoadSpells','_SaveSpellCooldowns','_LoadSpellCooldowns'])
enums=block(h,'enum PetSpellState')+';'+block(h,'enum PetSpellType')+';'+block(ch,'enum ActiveStates')+';'
records=json.loads((T/'dependency-records.json').read_text());grants=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];assert len(grants)==88
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@NATIVE@',native).replace('@GRANTS@',','.join(str(i) for i in grants))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS whole native PetSave/LoadSpells and Save/LoadCooldowns: all88 frozen grants with3autocastpreferences, serializedunchanged/new/changed/family/removed handling, repeated replacement, actualcooldownexpiry/floor/infinity and missingrecord/empty/ownerpacket cases. SQL query/storage/result transport and addSpell insertion adapters; native acquisition/rank/actionbar gates separate; no live persistence mutation.')
