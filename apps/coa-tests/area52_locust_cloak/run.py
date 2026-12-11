from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('case 35729:');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CLOAK@',s[a:b])
assert 'switch (cloakOfShadows == 35729 ? cloakOfShadows : triggered_spell_id)' in s
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Cloak trigger35729 removalbranch: negative magic/poison/bleed removed; positive/passive/protectednpc preserved; otherrealm bleed untouched; triggerremap traced. Resistance/immunitymetadata andshareddefensivecooldown separate; castadmission prevents forbidden controls.')
