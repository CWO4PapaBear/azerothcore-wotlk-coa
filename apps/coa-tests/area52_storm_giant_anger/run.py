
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
support=(root/'src/server/coa/Area52HopliteSupport.inc').read_text()
support=support[support.index('class spell_area52_hoplite_support_proc'):]
methods='\n'.join(function(support,signature) for signature in ['bool Load()','bool Check(ProcEventInfo&','void Handle(AuraEffect const*'])
tick=function((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleObsModPowerAuraTick(')
records=json.loads((scope/'dependency-records.json').read_text())
checks=[]
signed=lambda x:x if x<2147483648 else x-4294967296
for sid,rank in [(12296,1),(812296,2),(812297,3)]:
    row=records[str(sid)]['fields']
    assert row[71]==6 and row[95]==21 and row[98]==3000 and row[110]==1
    assert signed(row[80])+row[74]==rank*2
    assert row[96]==107 and row[111]==12 and signed(row[81])+row[75]==rank*50
    checks.append(f'''{{AuraEffect effect;effect.id={sid};effect.m_amount={signed(row[80])+row[74]};Unit target,caster;
    effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power=={rank*20});assert(target.logs==1);assert(target.threat.assist=={rank*10});
    target.power=990;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==1000);assert(target.threat.assist=={rank*10+5});
    int logs=target.logs;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.logs==logs);
    target.power=0;target.alive=false;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);target.alive=true;
    target.immune=true;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);assert(effect.immuneTicks==1);target.immune=false;
    target.player=true;sScriptMgr->allow=false;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);sScriptMgr->allow=true;
    target.maximum=0;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);
    }}''')
cap=records['812288']['fields']
assert cap[71]==6 and cap[95]==87 and signed(cap[80])+cap[74]==-30 and cap[110]==127
dur=(scope/'dbc/SpellDuration.dbc').read_bytes()
import struct
_,count,fields,size,pool=struct.unpack_from('<4s4I',dur)
duration={row[0]:row[1] for row in struct.iter_unpack('<4I',dur[20:20+count*size])}
assert duration[cap[40]]==4000
assert records['812297']['fields'][118]==812288
binding=(scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text().splitlines()
assert '812297\tspell_area52_hoplite_support_proc' in binding
metadata=function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('METADATA',metadata),('METHODS',methods),('TICK',tick),('CASES','\n'.join(checks))]:code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS native Anger Management periodic rage tick at all ranks, native Charge capstone admission and helper dispatch, exact binding and three-second 30% helper data. Aura installation, timer scheduler and final generic damage-taken consumer are separate gates.')
