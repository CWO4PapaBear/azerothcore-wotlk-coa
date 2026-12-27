from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
s=(ROOT/'src/server/coa/Area52ShadowseerSpells.inc').read_text().split('class aura_area52_backdraft',1)[0];code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',s)
spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();assert 'CallScriptBeforeHitHandlers' in spell and 'CallScriptAfterHitHandlers' in spell
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Fury of Void script class: only owned active rank3 and authorized aura, successful hostile alive targets, multiple victims, miss/immune/dead/friendly/othermode/stale/unselected rejection, duplicate per-target protection, fresh next cast and helper validation. Native Purge dispel selection/charge/resist consumer and all5 rank bindings are separate gates; caster/target/talent APIs adapted.')
