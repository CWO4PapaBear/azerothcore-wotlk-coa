from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
required=auras[auras.index('    bool const area52Clearcasting ='):]
required=required[:required.index('    // do checks using conditions table')]
parts={'CHANCE':function(auras,'float Aura::CalcProcChance('),
       'PPM':function(unit,'float Unit::GetPPMProcChance(').replace('Unit::','Player::'),
       'PREPARE':function(auras,'void Aura::PrepareProcToTrigger('),
       'CONSUME':function(auras,'void Aura::ConsumeProcCharges('),
       'REQUIRED':required}
records=json.loads((scope/'dependency-records.json').read_text())
rows={int(r[0]):r for r in [line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines()]}
for sid,ppm in [(51528,2),(51529,4),(51530,6)]:
    assert float(rows[sid][12])==ppm
    assert records[str(sid)]['fields'][116:119]==[53817,853817,853818]
for sid in [53817,853817,853818]:
    row=records[str(sid)]['fields']
    assert row[36]==1 and row[49]==5
assert int(rows[53817][10])==8
code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in parts.items():code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Maelstrom native CalcProcChance and weapon-speed PPM for2/4/6PPM, actual used-mod requirement, PrepareProcToTrigger and ConsumeProcCharges; all three one-charge helpers and1..5stacks remove together per-helper only after a qualifying cast, protected-resource and prevented preparation controls. DBC/SQL fallback, weapon speed, aura installation, spell dispatch and auto-generated helper entries remain adapters/source-traced gates; full proc scheduling not executed.')
