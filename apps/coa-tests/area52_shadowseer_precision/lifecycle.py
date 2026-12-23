from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['SHADOWSEER_SCOPE'])
def function(text,signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]
native=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
sync=function(native,'static bool SynchronizeThreatCapstones(')
order=function(native,'bool SynchronizeTalentRanks(')
assert order.index('player->learnSpell(spell)')<order.index('changed |= SynchronizeThreatCapstones(player);')
records=json.loads((scope/'dependency-records.json').read_text())
row=records['957339']['fields']
assert row[71]==6 and row[95]==10 and row[110]==127
amount=row[80] if row[80]<2147483648 else row[80]-4294967296
amount+=1 if row[74] else 0
assert amount==-20
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',sync)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS production shared threat capstone reconciliation: either/both maximum talents produce one helper, lower ranks reject, missing helper restores, downgrade/removal clears, independent ownership survives, repeated updates do not recast, other-realm/pre-world controls. Pinned helper gives -20% all-school threat. Player/aura installation and full ThreatManager damage pipeline are adapter/separate gates; current-rank authorization is separately tested.')
