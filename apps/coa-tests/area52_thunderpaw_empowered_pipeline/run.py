from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/Area52Thunderpaw.inc').read_text()
native=block(source,'class aura_area52_thunderpaw_electrified')+';'+block(source,'class aura_area52_thunderpaw_empowered_talent')+';'
base=(root/'apps/coa-tests/area52_thunderpaw_empowered_nature/harness.cpp').read_text().split('struct Hook{')[0]
base=base.replace('@RANK@',block(source,'uint32 EmpoweredRank('))
base=base.replace('struct AuraEffect{','struct AuraEffect{int GetEffIndex()const{return 1;}')
script=(root/'src/server/game/Spells/SpellScript.cpp').read_text();auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();loader=(root/'src/server/game/Scripting/ScriptDefines/SpellScriptLoader.cpp').read_text()
sql=(scope/'staged/server/empowered-nature.apply.sql').read_text();old=(scope/'staged/server/empowered-legacy.apply.sql').read_text()
assert "(965986, 'aura_area52_thunderpaw_electrified')" in sql
assert "(-30798, 'aura_area52_thunderpaw_empowered_talent')" in old
registration=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
for name in ['aura_area52_thunderpaw_electrified','aura_area52_thunderpaw_empowered_talent']:assert 'RegisterSpellScript('+name+');' in registration
code=Path(__file__).with_name('pipeline.cpp').read_text().replace('@BASE@',base).replace('@NATIVE@',native)
for token,text in [('LOAD',block(script,'bool AuraScript::_Load(')),('CREATE',block(loader,'void ScriptMgr::CreateAuraScripts(')),('AURAL OAD'.replace(' ',''),block(auras,'void Aura::LoadScripts(')),('CHECK',block(auras,'bool Aura::CallScriptCheckProcHandlers(')),('PROC',block(auras,'bool Aura::CallScriptEffectProcHandlers('))]:code=code.replace('@'+token+'@',text)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native script factory traversal, Aura::LoadScripts, AuraScript::_Load with no attached application, and native proc-check/effect callback loops executing both real staged scripts. Both talent ranks legacy proc blocked only Area52; Nature correct effect42/index1 delivers one965987 with aura context, missing bindings/factories rejected, otherrealm/NPC remain loaded but ineligible. Registry storage/factories, script frame bookkeeping and handler member descriptors are explicit adapters populated from staged binding contract; native SQL loader/event gate and coefficient consumer separate passing checks.')
