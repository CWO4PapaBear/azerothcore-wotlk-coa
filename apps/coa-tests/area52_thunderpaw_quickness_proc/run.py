from pathlib import Path
import subprocess,tempfile,re
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(root/'src/server/coa/AscensionDummyFixShaman.cpp').read_text();aura=block(aura,'class spell_dummyfix_shaman_mental_quickness')
defs=(root/'src/server/game/Spells/SpellMgr.h').read_text()+(root/'src/server/shared/SharedDefines.h').read_text()
constants=[block(defs,'enum ProcFlags')+';']
for name in ['PROC_SPELL_PHASE_HIT','SPELL_DAMAGE_CLASS_MELEE','SPELL_DAMAGE_CLASS_RANGED']:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9A-Fa-f]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@UNIT@',block(unit,'static void TriggerArea52MentalQuickness(')).replace('@CHECK@',block(aura,'    bool CheckProc(')).replace('@CONSTANTS@','\n'.join(constants))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native Mental Quickness unit trigger and legacy aura-proc admission: Area52 duplicate/early15..75% buffs excluded, final-rank+primary+melee/ranged+phase/damage gates, noauto/spellcritical dependency, opposite buff cleanup and stable repeated hits; other-realm legacy proc retained. Native buffamount/duration and final percentage consumer separate gates.')
