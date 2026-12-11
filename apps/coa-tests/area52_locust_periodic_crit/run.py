from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('float AuraEffect::CalcPeriodicCritChance(');b=s.index('\nbool AuraEffect::IsAffectedOnSpell',a)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTION@',s[a:b])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS full native periodiccrit calculation: Serpent allranks/authorizedreplacement without T9, ranged stat, victim reduction/clamp, explicitperiodiccrit no doublecount, nullcaster/target andotherrealm/unrelated isolation. RNG/hit resolution adapters; actual periodic tick consumes storedcrit separately traced.')
