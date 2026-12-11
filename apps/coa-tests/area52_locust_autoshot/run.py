from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=source.index('void Unit::_UpdateAutoRepeatSpell()');b=source.index('\nbool Unit::CanSparringWith',a)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@UPDATE@',source[a:b])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native AutoShot repeat timer, movement/cast/retry distinctions, wand isolation, attack timer resets and absence after cancel. prepare and CheckCast are adapters; actual combat hit resolution separate.')
