
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();warlock=(R/'src/server/coa/AscensionDummyFixWarlock.cpp').read_text();a=warlock.index('struct FamilyFlag');b=warlock.index('class spell_dummyfix_warlock_soul_harvest',a)
native=block(unit,'int32 Unit::CalcSpellDuration(')+'\n'+block(warlock,'bool TargetHasFamilyAura(')+'\n'+warlock[a:b]+block(warlock,'class spell_dummyfix_warlock_soul_harvest')+';'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native UnitCalcSpellDuration and bound SoulHarvest aura script composed in activation order: zero through10targets, every5DoT kind, multiple DoTs counted once, foreign/removed/dead/missing targets, 24sec cap, pet timer synchronization and nonArea52 path. Grid/world lookup/interaction-chain and packet transport adapted.')
