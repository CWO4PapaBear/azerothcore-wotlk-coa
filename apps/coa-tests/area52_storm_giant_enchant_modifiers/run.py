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

cases=[]
signed=lambda value:value if value<2147483648 else value-4294967296
specs=[(916261,0,324,403,0,5,108),(916261,1,52127,403,3,5,108),
       (916041,0,403,324,7,2,107),(916041,0,421,324,7,2,107),
       (912287,0,6343,403,14,-10,107),(912287,1,6343,403,0,3,108),
       (965561,0,51525,403,18,3,107),(965561,1,324,403,4,1,107),
       (965561,2,324,403,0,3,108),(930675,0,30675,324,18,3,107),
       (930675,0,30678,324,18,3,107),(930675,0,30679,324,18,3,107)]
for enchant,effect_index,positive,negative,op,amount,kind in specs:
    row=records[str(enchant)]['fields']
    for copies in range(4):
        for enabled in [False,True]:
            setup=f'{{ SpellInfo talent;talent.Id={enchant};talent.SpellFamilyName={row[208]};'
            for index in range(3):
                setup+=f'talent.Effects[{index}]={{{index},{row[71+index]},{row[95+index]},{signed(row[80+index])},{signed(row[74+index])},{row[110+index]},flag96({row[122+index*3]},{row[123+index*3]},{row[124+index*3]})}};'
            setup+=f'Area52WindMetadataEnabled={str(enabled).lower()};ConfigureArea52WindTalents(&talent);'
            for spell_id in [positive,negative]:
                data=records[str(spell_id)]['fields']
                setup+=f'{{SpellInfo target;target.Id={spell_id};target.SpellFamilyName={data[208]};target.SpellFamilyFlags=flag96({data[209]},{data[210]},{data[211]});'
                for base in ([7,14,20] if enchant==930675 else [10,100,300]):
                    flat=kind==107
                    effective_amount=amount
                    if enchant==930675 and not enabled:
                        flat=False
                        effective_amount=15
                    expected=base
                    if spell_id==positive:
                        expected=base+effective_amount*copies if flat else base*(1+effective_amount*copies/100)
                    setup+=f'assert(std::abs(Player().apply(talent,target,{base}.f,{op},{effect_index},{copies})-({float(expected)}f))<0.001f);'
                setup+='}'
            cases.append(setup+'}')
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('ENUMS',enums),('AFFECTED',affected),('METADATA',metadata),('AGGREGATION',aggregation),('FINAL',final),('CASES','\n'.join(cases))]:
    code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS five generic enchants: native metadata, family admission and modifier aggregation; zero to three copies, positive and unrelated targets, all Overload base ranks, disabled Area52 controls. Aura installation and event dispatch remain separate gates.')
