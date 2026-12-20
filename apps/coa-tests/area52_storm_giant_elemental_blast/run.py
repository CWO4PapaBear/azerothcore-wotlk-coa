
from pathlib import Path
import json
import os
import re
import struct
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
source=(root/'src/server/coa/AscensionWildcardElementalBlast.cpp').read_text()
companion=(root/'src/server/coa/AscensionDummySystemHealing.cpp').read_text()
buff_enum=function(source,'enum ElementalBlastSpells')+';'
blast=function(source,'class spell_ascension_wildcard_elemental_blast')+';'
visual=function(companion,'class spell_dummysystem_healing_elemental_blast')+';'
blast=blast.replace('class spell_ascension','struct spell_ascension')
visual=visual.replace('class spell_dummysystem','struct spell_dummysystem')
lord=re.search(r'constexpr uint32 ELEMENTAL_LORD = (\d+);',companion)[1]
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text())
ranks=next(x['all_ranks'] for x in queue if x['root']==954807)
bindings=(scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text().splitlines()
for rank in ranks:
    assert str(rank)+'\tspell_ascension_wildcard_elemental_blast' in bindings
    assert str(rank)+'\tspell_dummysystem_healing_elemental_blast' in bindings
    row=records[str(rank)]['fields'];assert row[71:74]==[2,64,64] and row[116:119]==[0,954808,954810] and row[225]==28
for sid,kind in [('954842',290),('954843',65)]:
    row=records[sid]['fields'];assert row[71]==6 and row[95]==kind and row[80]+row[74]==5 and row[49]==0
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw)
durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+count*size])}
assert all(durations[records[sid]['fields'][40]]==8000 for sid in ['954842','954843'])
auras=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
parts={'BUFF_ENUM':buff_enum,'BLAST':blast,'VISUAL':visual,'LORD':lord,'RANKS':','.join(str(rank)+'u' for rank in ranks),'HASTE':function(auras,'void AuraEffect::HandleModCastingSpeed('),'TIMING':function(unit,'void Unit::ApplyCastTimePercentMod(')}
code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in parts.items():code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS native Elemental Blast both scripts across six bound ranks: exactly one caster buff after positive damage, both RNG outcomes, zero/negative/null/repeated-hit controls, fresh cast, missing helper validation and visual-only ElementalLord override. Actual5%nonstacking8sec helper data; native five-percent cast-speed timing apply/remove and mode/stronger-buff controls. Critical helper consumer separately qualified; random distribution, aura installation and duration scheduler are explicit boundaries.')
