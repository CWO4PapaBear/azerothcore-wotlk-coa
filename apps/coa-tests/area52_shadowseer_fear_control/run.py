
from pathlib import Path
import re,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();effect=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();defs=(R/'src/server/game/Entities/Unit/UnitDefines.h').read_text()
native='\n'.join([block(unit,'void Unit::SetFeared('),block(unit,'void Unit::SetControlled('),block(effect,'void AuraEffect::HandleModFear('),block(effect,'void AuraEffect::HandleBreakableCCAuraProc(')])
enums=block(defs,'enum UnitState')+';'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@ENUMS@',enums)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS full native HandleModFear, SetControlled, SetFeared and breakable-CC damage consumer: NPC/player/client control, fleeing source/delay, repeated apply, overlapping fear/stun/root, removal/death/mover controls, cumulative damage boundary. Geometry, movement generator and packet transport adapted; no live animation claim.')
