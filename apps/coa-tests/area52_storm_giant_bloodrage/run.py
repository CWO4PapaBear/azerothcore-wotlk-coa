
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

native_aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
code=code.replace('struct SpellInfo {','constexpr int SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1,SPELL_ATTR5_EXTRA_INITIAL_PERIOD=2;\nstruct SpellInfo {bool HasAttribute(int)const{return false;}')
code=code.replace('bool player=false,alive=true,immune=false,realm=true;','bool player=false,alive=true,immune=false,realm=true,receive=true;bool CanReceivePowerFromSpell(Powers)const{return receive;}')
code=code.replace('struct Base {bool IsPermanent()const{return true;}};','struct Base {bool permanent=true;int duration=10000;bool IsPermanent()const{return permanent;}int GetMaxDuration()const{return duration;}};')
code=code.replace('SpellInfo info;Base base;', 'SpellInfo info;SpellInfo const* m_spellInfo=&info;Base base;')
code=code.replace('uint32 id=0;int32 m_amount=0;','uint32 id=0,m_amplitude=1000;int32 m_amount=0;')
code=code.replace('void HandleObsModPowerAuraTick(Unit*,Unit*)const;','void HandleObsModPowerAuraTick(Unit*,Unit*)const;void HandlePeriodicEnergizeAuraTick(Unit*,Unit*)const;int32 GetTotalTicks()const;')
pos=code.index('int main()');code=code[:pos]+function(native_aura,'void AuraEffect::HandlePeriodicEnergizeAuraTick(')+'\n'+function(native_aura,'int32 AuraEffect::GetTotalTicks() const')+'\n'+code[pos:]
blood=records['29131']['fields'];assert blood[71]==6 and blood[95]==24 and blood[80]+blood[74]==10 and blood[98]==1000 and blood[110]==1 and duration[blood[40]]==10000
defs=(root/'src/server/shared/SharedDefines.h').read_text();import re
extra_initial=int(re.search(r'\bSPELL_ATTR5_EXTRA_INITIAL_PERIOD\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)[1],0);assert not blood[9]&extra_initial
tests=r"""
{AuraEffect effect;effect.id=29131;effect.m_amount=10;effect.base.permanent=false;Unit player,caster;assert(effect.GetTotalTicks()==10);for(int tick=0;tick<effect.GetTotalTicks();++tick)effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.power==100&&player.logs==10&&player.threat.assist==50);
player.power=995;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.power==1000&&player.threat.assist==52.5f);int logs=player.logs;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.logs==logs+1&&player.threat.assist==52.5f);
player.power=0;player.player=true;player.receive=false;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.power==0);player.receive=true;player.alive=false;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.power==0);player.alive=true;player.immune=true;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(effect.immuneTicks==1&&player.power==0);player.immune=false;
effect.m_amount=-10;effect.HandlePeriodicEnergizeAuraTick(&player,&caster);assert(player.power==0);effect.m_amount=10;effect.HandlePeriodicEnergizeAuraTick(&player,nullptr);assert(player.power==10&&player.threat.assist==52.5f);}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS native Anger Management periodic rage tick at all ranks, native Charge capstone admission and helper dispatch, exact binding and three-second 30% helper data. Aura installation, timer scheduler and final generic damage-taken consumer are separate gates.')

print('PASS full native Bloodrage periodic energize and GetTotalTicks:10ticks at1second/10internalrage each=10displayrage over10seconds; cap clipping, periodic log/threat, dead/immune/power-denied/negative amount/nullcaster cases. Actual elapsed timer scheduling remains outside deterministic tick execution. Initial20rage and8%base-health cost qualified separately.')
