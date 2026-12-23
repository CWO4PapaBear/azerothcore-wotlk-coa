
from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
records=json.loads((scope/'dependency-records.json').read_text())
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
predicate=function(unit,'[caster, spellProto](AuraEffect const* aurEff) -> bool')
native=function(effects,'bool AuraEffect::IsAffectedOnSpell(')
affected=function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected(')
metadata=function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')
row=records['965660']['fields'];assert row[71]==6 and row[95]==271 and row[110]==28 and row[80]+row[74]==10
assert row[208]==11 and row[122:125]==[0,0,0]
for sid,chance in [('51521',50),('51522',100)]:
    row=records[sid]['fields'];assert row[35]==chance and row[95:97]==[42,42] and row[116:118]==[63375,965660]
targets=[]
for record in records.values():
    row=record['fields']
    if row[71]==2:
        targets.append((row[0],row[208],row[209],row[210],row[211],row[225]))
assert targets
assert sum(bool(target[5]&28) for target in targets)>20
assert sum(not bool(target[5]&28) for target in targets)>20
assert len({target[1] for target in targets if target[5]&28})>=4
assert records['403']['fields'][225]==8 and records['133']['fields'][225]==4 and records['116']['fields'][225]==16
setup='\n'.join('{SpellInfo target;target.Id='+str(sid)+';target.SpellFamilyName='+str(family)+';target.SpellFamilyFlags=flag96('+str(a)+','+str(b)+','+str(c)+');target.school='+str(school)+';check(target);}' for sid,family,a,b,c,school in targets)
template=Path(__file__).with_name('harness.cpp').read_text()
for key,value in [('NATIVE',native),('AFFECTED',affected),('METADATA',metadata),('PREDICATE',predicate),('CASES',setup)]:template=template.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(template)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS native Improved Stormstrike school/family and caster-owned vulnerability admission across actual damaging dependency records; disabled-realm Shaman-only baseline retained, wrong caster/school/null rejected. Actual10%helper amount and both rank trigger payloads pinned. Generic damage multiplication separately qualified; proc scheduling/aura installation and20%base-mana consumer remain separate gates.')
