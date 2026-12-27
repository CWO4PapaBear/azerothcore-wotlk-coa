from pathlib import Path
import tempfile,subprocess
R=Path(__file__).resolve().parents[3]
s=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectSummonPet(');b=s.index('{',a);e=b+1;n=1
while n:n+=(s[e]=='{')-(s[e]=='}');e+=1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',s[a:e])
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS whole native EffectSummonPet: three real demon entries, AFP Hero hunter-context cooldown repair, legacy hunter and Tinker controls, same/different/dead pet, recall resources/aura filtering, failed/no caster/guardian/totem paths. Map, DB persistence, summon creation and packet transport are adapters; those are separate gates.')
