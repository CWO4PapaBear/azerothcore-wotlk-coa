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

effect_source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
parts['COST_HANDLER']=function(effect_source,'void AuraEffect::HandleModPowerCostPCT(')
check=function(effect_source,'bool AuraEffect::CheckEffectProc(')
start=check.index('            // Skip melee hits and spells with wrong school or zero cost')
parts['COST_GUARD']=check[start:check.index('            break;',start)]
cost=function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellInfo::CalcPowerCost(')
start=cost.index('    float powerCostMultiplier = caster->GetFloatValue(')
parts['COST_READ']=cost[start:cost.index(';',start)+1]
start=cost.index('    powerCost = int32(powerCost * (1.0f + powerCostMultiplier));')
parts['COST_STEP']=cost[start:cost.index(';',start)+1]
r=records['16246']['fields'];assert r[95]==72 and r[80]+1-4294967296==-30 and r[110]==28 and r[36]==2
assert rows[16246][11]=='6' and rows[16246][8]=='4' and rows[16246][15]=='2'

code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in parts.items():code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Clearcasting native30%FNF cost-field handler and native cost multiplier step, school/nonzero intrinsic cost admission, native preparation and two-charge removal, other-school/free-spell/null/percentage-only controls and field restoration on removal. Previous Maelstrom regressions retained. Full CalcPowerCost/other-modifier arbitration, aura install/removal dispatch and charge initialization are bounded adapters; final cost settlement and event scheduling remain separate gates.')
