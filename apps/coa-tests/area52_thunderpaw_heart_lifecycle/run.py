from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/AscensionFreePick.cpp').read_text();a=s.index('static bool SynchronizeHeartOfWild(');b=s.index('\nbool SynchronizeCarnageTalentHelpers(',a)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',s[a:b])
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Heart helper reconciliation: all ranks, Bear/Dire/Cat, rank upgrade/downgrade/removal, form removal/switch, idempotence, missing helper recovery, foreign and independent ownership, realm/world/authorization guards. Actual dispatcher and saved login remain separate gates.')
