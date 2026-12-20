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
effect_route=function((root/'src/server/game/Entities/Unit/Unit.cpp').read_text(),'float Unit::ApplyEffectModifiers(')
records=json.loads((scope/'dependency-records.json').read_text())
queue=json.loads((scope/'queue.json').read_text())

cases=[]
signed=lambda value:value if value<2147483648 else value-4294967296
specs=[(12287, 0, 6343, 403, 14, -40, 107), (12287, 1, 6343, 403, 0, 10, 108), (12287, 2, 6343, 403, 12, 40, 108), (12665, 0, 6343, 403, 14, -80, 107), (12665, 1, 6343, 403, 0, 20, 108), (12665, 2, 6343, 403, 12, 70, 108), (12666, 0, 6343, 403, 14, -120, 107), (12666, 1, 6343, 403, 0, 30, 108), (12666, 2, 6343, 403, 12, 100, 108), (12862, 0, 1464, 403, 10, -500, 107), (12862, 1, 1464, 403, 0, 10, 108), (12330, 0, 1464, 403, 10, -1000, 107), (12330, 1, 1464, 403, 0, 20, 108), (16041, 0, 403, 324, 7, 2, 107), (16041, 0, 421, 324, 7, 2, 107), (16041, 0, 51490, 324, 7, 2, 107), (816041, 0, 403, 324, 7, 4, 107), (816041, 0, 421, 324, 7, 4, 107), (816041, 0, 51490, 324, 7, 4, 107), (816042, 0, 403, 324, 7, 6, 107), (816042, 0, 421, 324, 7, 6, 107), (816042, 0, 51490, 324, 7, 6, 107), (43338, 0, 8042, 403, 14, -20, 108), (43338, 1, 8042, 403, 7, 2, 107), (43338, 0, 8050, 403, 14, -20, 108), (43338, 1, 8050, 403, 7, 2, 107), (43338, 0, 8056, 403, 14, -20, 108), (43338, 1, 8056, 403, 7, 2, 107), (843338, 0, 8042, 403, 14, -40, 108), (843338, 1, 8042, 403, 7, 4, 107), (843338, 0, 8050, 403, 14, -40, 108), (843338, 1, 8050, 403, 7, 4, 107), (843338, 0, 8056, 403, 14, -40, 108), (843338, 1, 8056, 403, 7, 4, 107), (843339, 0, 8042, 403, 14, -60, 108), (843339, 1, 8042, 403, 7, 6, 107), (843339, 2, 8042, 403, 0, 12, 108), (843339, 0, 8050, 403, 14, -60, 108), (843339, 1, 8050, 403, 7, 6, 107), (843339, 2, 8050, 403, 0, 12, 108), (843339, 0, 8056, 403, 14, -60, 108), (843339, 1, 8056, 403, 7, 6, 107), (843339, 2, 8056, 403, 0, 12, 108), (62097, 0, 403, 324, 24, 7, 108), (62097, 0, 421, 324, 24, 7, 108), (62098, 0, 403, 324, 24, 14, 108), (62098, 0, 421, 324, 24, 14, 108), (62099, 0, 403, 324, 24, 20, 108), (62099, 0, 421, 324, 24, 20, 108), (63370, 1, 8042, 403, 0, 5, 108), (63370, 1, 8050, 403, 0, 5, 108), (63370, 1, 8056, 403, 0, 5, 108), (63370, 1, 954807, 403, 0, 5, 108), (63370, 2, 8050, 403, 22, 5, 108), (63372, 1, 8042, 403, 0, 10, 108), (63372, 1, 8050, 403, 0, 10, 108), (63372, 1, 8056, 403, 0, 10, 108), (63372, 1, 954807, 403, 0, 10, 108), (63372, 2, 8050, 403, 22, 10, 108), (863372, 1, 8042, 403, 0, 15, 108), (863372, 1, 8050, 403, 0, 15, 108), (863372, 1, 8056, 403, 0, 15, 108), (863372, 1, 954807, 403, 0, 15, 108), (863372, 2, 8050, 403, 22, 15, 108), (51483, 0, 421, 403, 11, -750, 107), (51483, 2, 8050, 403, 22, 20, 108), (51485, 0, 421, 403, 11, -1500, 107), (51485, 2, 8050, 403, 22, 40, 108), (51486, 0, 421, 403, 11, -2500, 107), (51486, 2, 8050, 403, 22, 60, 108), (53817, 0, 403, 324, 10, -20, 108), (53817, 1, 403, 324, 38, -2, 108), (53817, 0, 421, 324, 10, -20, 108), (53817, 1, 421, 324, 38, -2, 108), (53817, 0, 51505, 324, 10, -20, 108), (53817, 1, 51505, 324, 38, -2, 108), (853817, 0, 116, 324, 10, -20, 108), (853817, 1, 116, 324, 38, -2, 108), (853818, 0, 133, 324, 10, -20, 108), (853818, 1, 133, 324, 38, -2, 108), (53817, 0, 8004, 324, 10, -20, 108), (53817, 1, 8004, 324, 38, 0, 108)]
elemental_weapons_specs=[(16266, 1, 10400, 403, 12, 20, 108), (16266, 1, 15567, 403, 12, 20, 108), (16266, 1, 15568, 403, 12, 20, 108), (16266, 1, 15569, 403, 12, 20, 108), (16266, 1, 16311, 403, 12, 20, 108), (16266, 1, 16312, 403, 12, 20, 108), (16266, 1, 16313, 403, 12, 20, 108), (16266, 1, 58784, 403, 12, 20, 108), (16266, 1, 58791, 403, 12, 20, 108), (16266, 1, 58792, 403, 12, 20, 108), (16266, 0, 965990, 403, 12, 33, 108), (16266, 0, 51940, 403, 12, 33, 108), (16266, 0, 51989, 403, 12, 33, 108), (16266, 0, 52004, 403, 12, 33, 108), (16266, 0, 52005, 403, 12, 33, 108), (16266, 0, 52007, 403, 12, 33, 108), (16266, 0, 52008, 403, 12, 33, 108), (16266, 2, 25504, 403, 0, 10, 108), (16266, 2, 33750, 403, 0, 10, 108), (29079, 1, 10400, 403, 12, 40, 108), (29079, 1, 15567, 403, 12, 40, 108), (29079, 1, 15568, 403, 12, 40, 108), (29079, 1, 15569, 403, 12, 40, 108), (29079, 1, 16311, 403, 12, 40, 108), (29079, 1, 16312, 403, 12, 40, 108), (29079, 1, 16313, 403, 12, 40, 108), (29079, 1, 58784, 403, 12, 40, 108), (29079, 1, 58791, 403, 12, 40, 108), (29079, 1, 58792, 403, 12, 40, 108), (29079, 0, 965990, 403, 12, 66, 108), (29079, 0, 51940, 403, 12, 66, 108), (29079, 0, 51989, 403, 12, 66, 108), (29079, 0, 52004, 403, 12, 66, 108), (29079, 0, 52005, 403, 12, 66, 108), (29079, 0, 52007, 403, 12, 66, 108), (29079, 0, 52008, 403, 12, 66, 108), (29079, 2, 25504, 403, 0, 20, 108), (29079, 2, 33750, 403, 0, 20, 108), (29080, 1, 10400, 403, 12, 60, 108), (29080, 1, 15567, 403, 12, 60, 108), (29080, 1, 15568, 403, 12, 60, 108), (29080, 1, 15569, 403, 12, 60, 108), (29080, 1, 16311, 403, 12, 60, 108), (29080, 1, 16312, 403, 12, 60, 108), (29080, 1, 16313, 403, 12, 60, 108), (29080, 1, 58784, 403, 12, 60, 108), (29080, 1, 58791, 403, 12, 60, 108), (29080, 1, 58792, 403, 12, 60, 108), (29080, 0, 965990, 403, 12, 100, 108), (29080, 0, 51940, 403, 12, 100, 108), (29080, 0, 51989, 403, 12, 100, 108), (29080, 0, 52004, 403, 12, 100, 108), (29080, 0, 52005, 403, 12, 100, 108), (29080, 0, 52007, 403, 12, 100, 108), (29080, 0, 52008, 403, 12, 100, 108), (29080, 2, 25504, 403, 0, 30, 108), (29080, 2, 33750, 403, 0, 30, 108)]
specs += elemental_weapons_specs
anger_specs=[(12296, 1, 100, 403, 12, 50, 107), (12296, 1, 6178, 403, 12, 50, 107), (12296, 1, 11578, 403, 12, 50, 107), (812296, 1, 100, 403, 12, 100, 107), (812296, 1, 6178, 403, 12, 100, 107), (812296, 1, 11578, 403, 12, 100, 107), (812297, 1, 100, 403, 12, 150, 107), (812297, 1, 6178, 403, 12, 150, 107), (812297, 1, 11578, 403, 12, 150, 107)]
specs += anger_specs
for enchant,effect_index,positive,negative,op,amount,kind in specs:
    row=records[str(enchant)]['fields']
    for copies in (range(6) if enchant in [53817,853817,853818] else [1]):
        for enabled in [False,True]:
            setup=f'{{ SpellInfo talent;talent.Id={enchant};talent.SpellFamilyName={row[208]};'
            for index in range(3):
                setup+=f'talent.Effects[{index}]={{{index},{row[71+index]},{row[95+index]},{signed(row[80+index])},{signed(row[74+index])},{row[110+index]},flag96({row[122+index*3]},{row[123+index*3]},{row[124+index*3]})}};'
            setup+=f'Area52WindMetadataEnabled={str(enabled).lower()};ConfigureArea52WindTalents(&talent);'
            for spell_id in [positive,negative]:
                data=records[str(spell_id)]['fields']
                setup+=f'{{SpellInfo target;target.Id={spell_id};target.SpellFamilyName={data[208]};target.SpellFamilyFlags=flag96({data[209]},{data[210]},{data[211]});'
                for base in ([7,14,20] if enchant==930675 else [3000]):
                    flat=kind==107
                    effective_amount=amount
                    if enchant==930675 and not enabled:
                        flat=False
                        effective_amount=15
                    if enchant in [53817,853817,853818] and effect_index==1 and not enabled:
                        effective_amount=0
                    expected=base
                    if spell_id==positive:
                        expected=base+effective_amount*copies if flat else base*(1+effective_amount*copies/100)
                    setup+=f'assert(std::abs(Player().apply(talent,target,{base}.f,{op},{effect_index},{copies})-({float(expected)}f))<0.001f);'
                if enchant in [16266,29079,29080,12296,812296,812297] and op==12:
                    expected_route=(3000+amount if kind==107 else 3000*(1+amount/100)) if spell_id==positive else 3000
                    setup+=f'{{Player actor;actor.activeTalent=&talent;actor.activeTarget=&target;Unit unit;unit.owner=&actor;assert(std::abs(unit.ApplyEffectModifiers(&target,1,3000.f)-({float(expected_route)}f))<0.001f);assert(unit.ApplyEffectModifiers(&target,0,3000.f)==3000.f);assert(unit.ApplyEffectModifiers(&target,2,3000.f)==3000.f);}}'
                setup+='}'
            cases.append(setup+'}')
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('EFFECT_ROUTE',effect_route),('ENUMS',enums),('AFFECTED',affected),('METADATA',metadata),('AGGREGATION',aggregation),('FINAL',final),('CASES','\n'.join(cases))]:
    code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Elemental Weapons all ranks and enhancement rank masks; native generic talent modifiers across all investment ranks, family targets and unrelated controls; Maelstrom zero-to-five stacks, six eligible spells and PvP-only penalty metadata with disabled-realm controls. Proc acquisition/consumption and complete damage call chains remain separate gates.')
