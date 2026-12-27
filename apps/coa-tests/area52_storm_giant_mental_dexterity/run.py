from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
shared=(root/'src/server/shared/SharedDefines.h').read_text()
enums=function(shared,'enum Stats')+';'
enums+=function((root/'src/server/game/Entities/Unit/Unit.h').read_text(),'enum CombatRating')+';'
metadata=function((root/'src/server/coa/AscensionDummyFixShaman.cpp').read_text(),'void ApplyAscensionDummyFixShamanContracts(')
handler=function((root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleModRatingFromStat(')
rating=function((root/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text(),'void Player::UpdateRating(')
rating=rating[:rating.index('    bool affectStats =')]+'}\n'
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for sid in [51883,51884,51885]:
    row=records[str(sid)]['fields'];setup.append('{SpellInfo info;info.Id='+str(sid)+';')
    for i in range(3):
        bp=row[80+i];bp=bp if bp<2147483648 else bp-4294967296
        setup.append(f'info.Effects[{i}]={{{row[95+i]},{bp},{row[110+i]},{row[113+i]},0,0}};')
    setup.append('check(info,'+str([51883,51884,51885].index(sid)+1)+');}')
code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in [('ENUMS',enums),('METADATA',metadata),('HANDLER',handler),('RATING',rating),('SETUP','\n'.join(setup))]:code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Mental Dexterity native metadata correction, HandleModRatingFromStat and native rating aggregation prefix: all3ranks,5/10/15%Intellect to all hit ratings, capstone10%Intellect melee crit/10%Agility spell crit, stat changes, fractional truncation, remove/reapply, unrelated ratings and wrong handle modes. Aura attachment and final rating-to-percent lookup remain boundary adapters; full stat pipeline not executed.')
