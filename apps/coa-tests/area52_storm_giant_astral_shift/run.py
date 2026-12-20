from pathlib import Path
import json
import os
import struct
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
freepick=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
activation=function(freepick,'void OnAstralShiftControl(')
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
dispatch=function(effects,'void AuraEffect::HandleEffect(AuraApplication*')
assert dispatch.index('if ((apply && aurApp->GetRemoveMode()) || prevented)')<dispatch.index('OnAstralShiftControl')<dispatch.index('(*this.*handler)')
shaman=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text()
start=shaman.index('class spell_sha_astral_shift :')
shaman=shaman[start:shaman.index('\n};',start)+3]
absorb=function(shaman,'    void Absorb(')
shared=(root/'src/server/shared/SharedDefines.h').read_text()
unit=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
defines=(root/'src/server/game/Spells/SpellDefines.h').read_text()
aura_defines=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
enums='\n'.join(function(shared,'enum '+name)+';' for name in ['Mechanics','SpellSchools','SpellSchoolMask'])
enums+=function(unit,'enum CurrentSpellTypes')+';'
state_source=defines if 'enum SpellState' in defines else (root/'src/server/game/Spells/Spell.h').read_text()
enums+=function(state_source,'enum SpellState')+';'
enums+=function(aura_defines,'enum AuraType')+';'
enums+=function(aura_defines,'enum AuraEffectHandleModes')+';'
unit_defines=(root/'src/server/game/Entities/Unit/UnitDefines.h').read_text()
enums+=function(unit_defines,'enum UnitFlags :')+';'
records=json.loads((scope/'dependency-records.json').read_text())
assert [records[str(sid)]['fields'][80]+1 for sid in [51474,51478,51479]]==[4,7,10]
row=records['411252']['fields']
assert row[71]==6 and row[95]==87 and row[110]==127 and row[80]==4294967270 and row[74]==1
data=(scope/'dbc/SpellDuration.dbc').read_bytes()
_,count,fields,size,_=struct.unpack_from('<4s4I',data)
duration={r[0]:r[1] for r in struct.iter_unpack('<Iiii',data[20:20+count*size])}
assert duration[row[40]]==6000
assert '{51479, 411252}' in function(freepick,'bool SynchronizeTalentRanks(')
base=function(shaman,'    bool Load()').replace(' override','')
amount=function(shaman,'    void CalculateAmount(')
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('ENUMS',enums),('ACTIVATION',activation),('DISPATCH',dispatch),('LOAD',base),('ABSORB',absorb),('AMOUNT',amount)]:code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS actual Astral Shift activation, native AuraEffect dispatch-before-control ordering and actual base absorb methods: Nature offensive casts/channels,3control types, max/foreign/lower talent, idle/instant/triggered/healing/wrong-school/completed cast, prevented/inactive/removed/reapply/removal controls and other-realm/NPC rejection. Existing helper data is25%/6000ms; empowered suppresses normal absorb, normal control absorb resumes afterward. Control implementation, aura installation, elapsed clock and final percent-taken consumer remain separate boundaries/gates.')
