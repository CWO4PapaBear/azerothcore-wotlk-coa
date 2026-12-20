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
cleanup=cleanup[cleanup.index('    bool const elementalFocus'):cleanup.index('    changed |= SynchronizeCarnageTalentHelpers')]

focus_source=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text()
focus_source=function(focus_source,'class spell_sha_elemental_focus : public AuraScript')+';'
focus_source=focus_source.replace('class spell_sha_elemental_focus','struct spell_sha_elemental_focus')
init=function(mgr,'bool InitTriggerAuraData()\n{')
auto_loop=function(function(mgr,'void SpellMgr::LoadSpellProcs('),'    for (SpellInfo const* spellInfo : mSpellInfoMap)')
aura_header=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
constants={name:int(value,0) for name,value in re.findall(r'\b(SPELL_AURA_[A-Z0-9_]+|TOTAL_AURAS)\s*=\s*(0x[0-9A-Fa-f]+|[0-9]+)',aura_header)}
template=Path(__file__).with_name('harness.cpp').read_text()
needed=set(re.findall(r'\b(?:SPELL_AURA_[A-Z0-9_]+|TOTAL_AURAS)\b',init+auto_loop))
constant_code='\n'.join('constexpr unsigned '+name+'='+str(constants[name])+';' for name in sorted(needed) if name not in template.split('@AURA_CONSTANTS@')[0])
focus_setup=[]
for sid in [16164,816164]:
    row=records[str(sid)]['fields']
    focus_setup.append('{auto& info=manager.info['+str(sid)+'];info.Id='+str(sid)+';info.ProcFlags='+str(row[34])+';info.ProcChance='+str(row[35])+';info.ProcCharges='+str(row[36])+';info.SpellFamilyName='+str(row[208])+';')
    for i in range(3):focus_setup.append(f'info.Effects[{i}]={{{row[71+i]},{row[95+i]},{row[116+i]}}};')
    focus_setup.append('}')
rows={int(r[0]):r for r in (line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines())}
assert 816164 not in rows
r=rows[16164]
focus_setup.append('{auto& entry=manager.original[16164];')
for member,index in [('SchoolMask',1),('SpellFamilyName',2),('ProcFlags',6),('SpellTypeMask',7),('SpellPhaseMask',8),('HitMask',9),('AttributesMask',10),('DisableEffectsMask',11),('Chance',13),('Charges',15)]:focus_setup.append(f'entry.{member}={r[index]};')
focus_setup.append('entry.Cooldown=Milliseconds('+r[14]+');}')
focus_setup.append('assert(InitTriggerAuraData());manager.GenerateFocus({&manager.info[16164],&manager.info[816164]});assert(manager.original[816164].Chance==100&&manager.original[816164].SchoolMask==0&&manager.original[816164].HitMask==0);')
guard=function(freepick,'bool SynchronizeTalentProcHelpers(')
guard=guard[guard.index('{')+1:guard.index('    bool changed =')]
school=gate[gate.index('    // check school mask'):gate.index('    // check spell family')]
extra_parts={'FOCUS':focus_source,'INIT':init,'AURA_CONSTANTS':constant_code,'GEN':auto_loop,'FOCUS_SETUP':'\n'.join(focus_setup),'GUARD':guard,'SCHOOL':school}

code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in extra_parts.items():code=code.replace('@'+key+'@',value)
for marker,value in [('ENUMS',enums),('DISPATCH',dispatch),('CONSUME',consume),('FLAGS',flags),('PHASE',phase),('NATIVE',native),('METADATA',function((root/'src/server/coa/Area52WindTalents.inc').read_text(),'void ConfigureArea52WindTalents(')),('AUTO',auto),('CRIT',crit),('CRIT_AURA',crit_aura),('SETUP','\n'.join(setup)),('LEGACY_CHECK',check),('LEGACY_PROC',proc),('CLEANUP',cleanup)]:code=code.replace('@'+marker+'@',value)
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Elemental Focus native default-proc generation before realm readiness, actual scoped dispatcher50/100%FNFdirectcritical admission, all-school/hit/type/phase controls, preserved original cooldowns, native rank script Load and imbue exclusion, helper cleanup with native world/realm guard and independent/foreign/rank-downgrade controls. Previous Lightning Mastery regression retained. SQL transport/RNG/aura installation remain adapters; delayed and cost/charge paths separate gates.')
