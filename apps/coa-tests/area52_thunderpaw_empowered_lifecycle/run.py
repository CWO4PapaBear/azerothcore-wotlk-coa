from pathlib import Path
import subprocess,tempfile,sys
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=block((root/'src/server/coa/Area52Thunderpaw.inc').read_text(),'class TalentLifecycle final')+';'
assert 'new Area52Thunderpaw::TalentLifecycle();' in (root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('persistence.py'))],check=True)
print('PASS actual talent aura removal callback clears only owned Electrified on either rank removal; foreign source, other aura, NPC, other realm and null controls preserved. Native aura save/load rejection prevents restoring transient Electrified; older persistence assertions retained. Aura storage/registry/database are adapters; no live reconnect performed.')
