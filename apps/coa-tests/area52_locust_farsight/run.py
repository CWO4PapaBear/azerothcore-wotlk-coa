from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectAddFarsight(');b=s.index('\nvoid Spell::EffectUntrainTalents',a)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@EFFECT@',s[a:b])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual FarSight creation: launchphase/player/inworld guards, priorobject removal, exactradius/duration/destination forwarding, creationfailurecleanup andviewpoint. Native outdoors/cast/channel admission traced; renderedcamera/mapvisibility notsimulated.')
