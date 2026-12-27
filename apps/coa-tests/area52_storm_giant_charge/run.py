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
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
start=player.index('void Player::ApplyTargetedSpellModTrackingDamage(')
player=player[start:]
aggregation=function(player,'auto calculateSpellMod =')+';'
start=player.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)')
final=player[start:player.index('\n}',start)]
enums=function((root/'src/server/game/Spells/SpellDefines.h').read_text(),'enum SpellModOp')+';'
affected=function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected(')
metadata=function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')
records=json.loads((scope/'dependency-records.json').read_text())
queue=json.loads((scope/'queue.json').read_text())
charges=next(x['all_ranks'] for x in queue if x['root']==100)
cases=[]
for talent in [12285,12697,812285]:
    row=records[str(talent)]['fields']
    for enabled in [False,True]:
        setup=f'{{ SpellInfo talent;talent.Id={talent};talent.SpellFamilyName={row[208]};'
        for index in range(3):
            signed=lambda value:value if value<2147483648 else value-4294967296
            setup+=f'talent.Effects[{index}]={{{index},{row[71+index]},{row[95+index]},{signed(row[80+index])},{signed(row[74+index])},{row[110+index]},flag96({row[122+index*3]},{row[123+index*3]},{row[124+index*3]})}};'
        setup+=f'Area52WindMetadataEnabled={str(enabled).lower()};ConfigureArea52WindTalents(&talent);'
        setup+=f'assert(talent.Effects[0].BasePoints=={signed(row[80])});'
        bonus=5 if enabled and talent==812285 else 0
        if bonus:setup+='assert(talent.Effects[1].Effect==6&&talent.Effects[1].ApplyAuraName==107&&talent.Effects[1].EffectIndex==1&&talent.Effects[1].MiscValue==SPELLMOD_RANGE);'
        else:setup+='assert(!talent.Effects[1].Effect);'
        for target in charges+[6343,403,7922]:
            data=records[str(target)]['fields']
            expected=bonus if target in charges else 0
            setup+=f'{{ SpellInfo target;target.Id={target};target.SpellFamilyName={data[208]};target.SpellFamilyFlags=flag96({data[209]},{data[210]},{data[211]});for(float base:{{10.f,25.f,40.f}}){{Player p;float actual=p.range(talent,target,base);assert(actual==base+{expected});}}}}'
        cases.append(setup+'}')
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('ENUMS',enums),('AFFECTED',affected),('METADATA',metadata),('AGGREGATION',aggregation),('FINAL',final),('CASES','\n'.join(cases))]:
    code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Improved Charge all ranks: actual metadata correction, native family admission and modifier arithmetic, +5yd only at capstone, all Charge ranks and unrelated/root-payload exclusions, disabled Area52 control and preserved duration modifier. Aura installation, full replacement-origin dispatch, cast spatial tolerance and configuration startup order remain separate gates.')
