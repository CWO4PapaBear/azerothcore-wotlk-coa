from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]
native=(root/'src/server/coa/Area52Shamanism.inc').read_text()
modify=function((root/'src/server/game/Entities/Player/Player.cpp').read_text(),'void Player::ModifySpellCooldown(')
records=json.loads((scope/'dependency-records.json').read_text())
assert '33% chance' in records['62097']['description'] and '66% chance' in records['62098']['description'] and '100% chance' in records['62099']['description']
registration=function((root/'src/server/coa/AscensionHeroShaman.cpp').read_text(),'void AddSC_AscensionHeroShaman(')
assert registration.count('new area52_shamanism_cooldowns();')==1
chains=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    first,spell,rank=map(int,line.split())
    if first in [403,421,51490]:chains.append((first,spell))
setup='\n'.join('manager.roots['+str(spell)+']='+str(first)+';' for first,spell in chains)
eligible=','.join(str(spell)+'u' for first,spell in chains if first in [403,421])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@MODIFY@',modify).replace('@SETUP@',setup).replace('@ELIGIBLE@',eligible)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Shamanism actual native hit callback and ModifySpellCooldown: all LB/CL ranks,33/66/100% rank chances, one roll for both cooldowns, multi-target hits, replacement boundary, failed rolls, null/miss/zero/unrelated/other-realm/foreign-talent controls, inactive and sub-second cooldown expiration without unsigned underflow. Native registration checked; RNG outcome, current auras, clock and packet transport adapted. Existing spell scaling and EM haste still need their modifier gates.')
