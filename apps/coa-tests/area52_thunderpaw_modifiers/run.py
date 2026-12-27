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
records.update(json.loads((Path(os.environ['THUNDERPAW_SCOPE'])/'interaction-control-records.json').read_text()))

cases=[]
signed=lambda value:value if value<2147483648 else value-4294967296

specs=[]
for id in [92832,912287,103030,965561,954195,954196,954197,16035,16105,16106,16107,16108]:
 row=records[str(id)]['fields']
 for slot in range(3):
  if row[71+slot]!=6 or row[95+slot] not in [107,108]:continue
  op=row[110+slot];amount=signed(row[80+slot])+signed(row[74+slot]);mask=row[122+3*slot:125+3*slot]
  positive=[]
  candidates=[421] if id in [103030,92832] else [51525,324,26364] if id==965561 else [6343,46968] if id in [954195,954196,954197] else [6343] if id==912287 else [403,421,51490,8042]
  for target in candidates:
   other=records[str(target)]['fields']
   if row[208]==other[208] and any(a&b for a,b in zip(mask,other[209:212])):positive.append(target)
  assert positive,(id,slot)
  for target in positive:specs.append((id,slot,target,133,op,amount,row[95+slot]))
for id in [31584,31585,31586]:
 r=records[str(id)]['fields'];assert r[96]==107 and r[111]==1
 for target in [91234,1191234]:specs.append((id,1,target,403,1,signed(r[81])+signed(r[75]),107))
for enchant,effect_index,positive,negative,op,amount,kind in specs:
    row=records[str(enchant)]['fields']
    for copies in (range(7) if enchant==92832 else range(4) if enchant in [912287,103030,965561] else [1]):
        for enabled in [False,True]:
            setup=f'{{ SpellInfo talent;talent.Id={enchant};talent.SpellFamilyName={row[208]};'
            for index in range(3):
                setup+=f'talent.Effects[{index}]={{{index},{row[71+index]},{row[95+index]},{signed(row[80+index])},{signed(row[74+index])},{row[110+index]},flag96({row[122+index*3]},{row[123+index*3]},{row[124+index*3]})}};'
            setup+=f'Area52WindMetadataEnabled={str(enabled).lower()};ConfigureArea52WindTalents(&talent);'
            for spell_id in [positive,negative]:
                data=records[str(spell_id)]['fields']
                setup+=f'{{SpellInfo target;target.Id={spell_id};target.SpellFamilyName={data[208]};target.SpellFamilyFlags=flag96({data[209]},{data[210]},{data[211]});'
                for base in ([3] if op==17 else [600] if op==14 else [3000]):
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
print('PASS selected Thunderpaw all-rank/copy native modifier cases; native masks/aggregation and unrelated controls. Prior fixture caption: Elemental Weapons all ranks and enhancement rank masks; native generic talent modifiers across all investment ranks, family targets and unrelated controls; Maelstrom zero-to-five stacks, six eligible spells and PvP-only penalty metadata with disabled-realm controls. Proc acquisition/consumption and complete damage call chains remain separate gates.')
