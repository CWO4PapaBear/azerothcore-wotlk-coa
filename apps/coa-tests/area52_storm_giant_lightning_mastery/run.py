from pathlib import Path
import json
import os
import re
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
header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
enums='\n'.join(function(header,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
shared=(root/'src/server/shared/SharedDefines.h').read_text()
enums+=function(shared,'enum SpellDmgClass')+';'
unit_header=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
damage_source=unit_header if 'enum DamageEffectType' in unit_header else shared
enums+=function(damage_source,'enum DamageEffectType')+';'
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text()
dispatch=function(mgr,'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')
gate=function(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')
flags=gate[gate.index('    if (!(eventInfo.GetTypeMask() & procEntry.ProcFlags))'):gate.index('    // check XP')]
phase=gate[gate.index('    // check spell type mask'):gate.rindex('}')]
auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
consume=function(auras,'void Aura::ConsumeProcCharges(')
native=(root/'src/server/coa/Area52LightningMastery.inc').read_text().replace('class aura_area52_lightning_mastery_generation','struct aura_area52_lightning_mastery_generation').replace('class aura_area52_raw_power','struct aura_area52_raw_power')
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
auto=function(unit,'[this, damageInfo, i](AuraEffect const* effect)')
crit=function(unit,'uint32 Unit::SpellCriticalDamageBonus(')
crit_aura=function(unit,'int32 Unit::GetTotalCritDamageBonusAuraModifier(')
records=json.loads((scope/'dependency-records.json').read_text())
setup=[]
for spell in [16578,16579,16580,453313,453314]:
    row=records[str(spell)]['fields']
    setup.append('{auto& info=manager.info['+str(spell)+'];info.Id='+str(spell)+';info.ProcChance='+str(row[35])+';')
    for slot in range(3):setup.append(f'info.Effects[{slot}]={{{row[71+slot]},{row[95+slot]},{row[116+slot]}}};')
    setup.append('}')
assert [records[str(spell)]['fields'][35] for spell in [16578,16579,16580]]==[33,66,100]
assert records['453313']['fields'][49]==50
buff=records['453314']['fields']
assert buff[95]==163 and buff[80]+1==50 and buff[110]==126
data=(scope/'dbc/SpellDuration.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',data)
durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',data[20:20+count*size])}
assert durations[buff[40]]==6000
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    first,spell,rank=map(int,line.split())
    if first in [403,421]:setup.append(f'manager.roots[{spell}]={first};')
legacy=(root/'src/server/coa/AscensionWildcardSkillcards.cpp').read_text()
legacy=legacy[legacy.index('class aura_wildcard_skillcard_proc '):]
check=function(legacy,'    bool Check(')
check=check[check.index('        if (GetId() == 16580'):check.index('        bool const stagger')]
proc=function(legacy,'    void Proc(')
proc=proc[proc.index('        if (GetId() == 16580'):proc.index('        uint32 const helper')]
freepick=(root/'src/server/coa/AscensionFreePick.cpp').read_text()
cleanup=function(freepick,'bool SynchronizeTalentProcHelpers(')
cleanup=cleanup[cleanup.index('    bool const lightningMastery'):cleanup.index('    changed |= SynchronizeCarnageTalentHelpers')]
code=Path(__file__).with_name('harness.cpp').read_text()
for marker,value in [('ENUMS',enums),('DISPATCH',dispatch),('CONSUME',consume),('FLAGS',flags),('PHASE',phase),('NATIVE',native),('METADATA',function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')),('AUTO',auto),('CRIT',crit),('CRIT_AURA',crit_aura),('SETUP','\n'.join(setup)),('LEGACY_CHECK',check),('LEGACY_PROC',proc),('CLEANUP',cleanup)]:code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Lightning Mastery actual eligibility/generation/spend scripts, scoped native proc entry and flag/type/phase/hit admission:33/66/100% generation parameters, direct/periodic/absorbed spell criticals, heal/auto/foreign/null/zero/noncrit controls;2%per stack through50, LB/CL/replacement spend only, one generation at max with legacy delegation, all-stack removal and valid zero-stack ConsumeProcCharges. Actual stale-helper cleanup and critical-damage consumer keep spell bonus while excluding Nature autoattacks. Script binding/storage/aura installation/RNG outcome/timers/Player origins are boundaries; native registration and exact SQL lifecycle require their separate gates.')
