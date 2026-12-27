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

warrior=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text();start=warrior.index('class spell_warr_retaliation');end=warrior.index('// 29707',start);retaliation=warrior[start:end]
check=function(retaliation,'bool CheckProc(');handle=function(retaliation,'void HandleEffectProc(')
cooldowns='\n'.join(function(auras,sig).replace('Aura::','CooldownAura::') for sig in ['bool Aura::IsProcOnCooldown(', 'void Aura::AddProcCooldown(TimePoint', 'void Aura::AddProcCooldown(SpellProcEntry'])
code=code.replace('EFFECT_0=0,EFFECT_1=1,','EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,')
code=code.replace('struct Unit {','struct Unit {bool front=true,stunned=false;bool isInFront(Unit*,float)const{return front;}bool HasUnitState(int)const{return stunned;}')
code=code.replace('assert(target==this&&triggered);','if(spell==20240){assert(target!=this&&target&&triggered);casts.push_back(spell);return;}assert(target==this&&triggered);')
code=code.replace('bool area=true,world=true;','bool area=true,world=true,cheat=false;bool GetCommandStatus(int)const{return cheat;}')
new=r"""
using TimePoint=std::chrono::steady_clock::time_point;
constexpr int UNIT_STATE_STUNNED=1,SPELL_WARRIOR_RETALIATION_DAMAGE=20240,UNIT_AURA_TYPE=1,CHEAT_COOLDOWN=1,SPELLMOD_DURATION=1;
struct Retaliation{Unit* owner;bool prevented=false;Unit* GetTarget(){return owner;}void PreventDefaultAction(){prevented=true;}
@CHECK@
@HANDLE@
};
struct CooldownAura{Unit* owner;TimePoint m_procCooldown{};uint32 GetId()const{return 20230;}int GetType()const{return UNIT_AURA_TYPE;}Unit* GetUnitOwner()const{return owner;}bool IsProcOnCooldown(TimePoint)const;void AddProcCooldown(TimePoint);void AddProcCooldown(SpellProcEntry const*,TimePoint);};
@COOLDOWNS@
""".replace('@CHECK@',check).replace('@HANDLE@',handle).replace('@COOLDOWNS@',cooldowns)
new='#include <cmath>\n#ifndef M_PI\n#define M_PI 3.14159265358979323846\n#endif\n'+new
pos=code.index('int main()');code=code[:pos]+new+code[pos:]
tests=r"""
{Player owner;Unit attacker;auto* entry=manager.GetSpellProcEntryForActor(20230,&owner);assert(entry&&entry->Chance==100&&entry->Cooldown.count()==1000&&entry->DisableEffectsMask==6&&entry->Charges==0&&entry->ProcsPerMinute==0);assert(!manager.GetSpellProcEntry(20230,false));owner.area=false;assert(!manager.GetSpellProcEntryForActor(20230,&owner));owner.area=true;assert(!manager.GetSpellProcEntryForActor(20230,nullptr));
DamageInfo damage;SpellInfo melee;ProcEventInfo event;event.actor=&attacker;event.target=&owner;event.info=&melee;event.damage=&damage;event.hit=PROC_HIT_NORMAL;
for(uint32 flag:{uint32(PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK),uint32(PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS)})for(uint32 hit:{uint32(PROC_HIT_NORMAL),uint32(PROC_HIT_CRITICAL),uint32(PROC_HIT_BLOCK),uint32(PROC_HIT_ABSORB)}){event.flags=flag;event.hit=hit;assert(eligible(*entry,event));}
for(uint32 flag:{uint32(PROC_FLAG_DONE_MELEE_AUTO_ATTACK),uint32(PROC_FLAG_TAKEN_RANGED_AUTO_ATTACK),uint32(PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS),uint32(PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG),uint32(PROC_FLAG_TAKEN_PERIODIC)}){event.flags=flag;assert(!eligible(*entry,event));}
event.flags=PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK;event.hit=PROC_HIT_MISS;assert(!eligible(*entry,event));event.hit=PROC_HIT_NORMAL;event.flags=PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS;event.type=PROC_SPELL_TYPE_HEAL;assert(!eligible(*entry,event));event.type=PROC_SPELL_TYPE_DAMAGE;
Retaliation aura{&owner};assert(aura.CheckProc(event));AuraEffect effect{};aura.HandleEffectProc(&effect,event);assert(aura.prevented&&owner.casts.back()==20240);owner.front=false;assert(!aura.CheckProc(event));owner.front=true;owner.stunned=true;assert(!aura.CheckProc(event));owner.stunned=false;event.actor=&owner;assert(!aura.CheckProc(event));
CooldownAura cooldown{&owner,{}};TimePoint now{};assert(!cooldown.IsProcOnCooldown(now));cooldown.AddProcCooldown(entry,now);assert(cooldown.IsProcOnCooldown(now)&&cooldown.IsProcOnCooldown(now+Milliseconds(999))&&!cooldown.IsProcOnCooldown(now+Milliseconds(1000)));owner.cheat=true;assert(!cooldown.IsProcOnCooldown(now));}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]


row=next(line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines() if line.startswith('16305\t'))
assert list(map(int,row[:11]))==[16305,0,0,0,0,0,65536,1,2,0,0] and int(row[14])==6000
assert records['16305']['fields'][35]==40 and records['16305']['fields'][118]==816305 and durations[records['816305']['fields'][40]]==12000
code=code.replace('uint32 GetId()const{return 20230;}','uint32 id=20230;uint32 GetId()const{return id;}')
tests=r"""
{Player owner;Unit victim;SpellInfo spell;spell.Id=16305;manager.info[16305]=spell;
SpellProcEntry base{};base.ProcFlags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;base.SpellTypeMask=PROC_SPELL_TYPE_DAMAGE;base.SpellPhaseMask=PROC_SPELL_PHASE_HIT;base.Chance=40;base.Cooldown=Milliseconds(6000);manager.original[16305]=base;
auto* entry=manager.GetSpellProcEntryForActor(16305,&owner);assert(entry&&entry!=&manager.original[16305]);assert(entry->Chance==40&&entry->Cooldown.count()==6000&&entry->SpellTypeMask==base.SpellTypeMask&&entry->SpellPhaseMask==base.SpellPhaseMask&&entry->SchoolMask==base.SchoolMask&&entry->HitMask==base.HitMask&&entry->DisableEffectsMask==base.DisableEffectsMask&&entry->Charges==base.Charges&&entry->AttributesMask==base.AttributesMask);
ProcEventInfo event;DamageInfo damage;event.actor=&owner;event.target=&victim;event.info=&spell;event.damage=&damage;event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_HIT;
for(uint32 school:{1u,2u,4u,8u,16u,32u,64u})for(uint32 flag:{uint32(PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS),uint32(PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS),uint32(PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG),uint32(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG),uint32(PROC_FLAG_DONE_PERIODIC)})for(uint32 hit:{uint32(PROC_HIT_NORMAL),uint32(PROC_HIT_CRITICAL)}){spell.school=school;event.flags=flag;event.hit=hit;assert(eligible(*entry,event));}
event.hit=PROC_HIT_NORMAL;for(uint32 flag:{uint32(PROC_FLAG_DONE_MELEE_AUTO_ATTACK),uint32(PROC_FLAG_DONE_RANGED_AUTO_ATTACK),uint32(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS)}){event.flags=flag;assert(!eligible(*entry,event));}
event.flags=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;event.type=PROC_SPELL_TYPE_HEAL;assert(!eligible(*entry,event));event.type=PROC_SPELL_TYPE_NO_DMG_HEAL;assert(!eligible(*entry,event));event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_CAST;assert(!eligible(*entry,event));event.phase=PROC_SPELL_PHASE_HIT;
for(uint32 hit:{uint32(PROC_HIT_MISS),uint32(PROC_HIT_DODGE),uint32(PROC_HIT_PARRY),uint32(PROC_HIT_IMMUNE)}){event.hit=hit;assert(!eligible(*entry,event));}
event.flags=PROC_FLAG_DONE_PERIODIC;event.hit=PROC_HIT_NORMAL;event.type=PROC_SPELL_TYPE_HEAL;assert(!eligible(*entry,event));event.type=PROC_SPELL_TYPE_NO_DMG_HEAL;assert(!eligible(*entry,event));event.type=PROC_SPELL_TYPE_DAMAGE;event.phase=PROC_SPELL_PHASE_CAST;assert(!eligible(*entry,event));event.phase=PROC_SPELL_PHASE_HIT;
owner.area=false;assert(manager.GetSpellProcEntryForActor(16305,&owner)==&manager.original[16305]);owner.area=true;assert(manager.GetSpellProcEntryForActor(16305,nullptr)==&manager.original[16305]);assert(!manager.GetSpellProcEntryForActor(16255,&owner));assert(manager.original[16305].ProcFlags==PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG);
CooldownAura cooldown{&owner,{}};cooldown.id=16305;TimePoint now{};cooldown.AddProcCooldown(entry,now);assert(cooldown.IsProcOnCooldown(now)&&cooldown.IsProcOnCooldown(now+Milliseconds(5999))&&!cooldown.IsProcOnCooldown(now+Milliseconds(6000)));
manager.original.erase(16305);assert(!manager.GetSpellProcEntryForActor(16305,&owner));
}
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Elemental Focus native default-proc generation before realm readiness, actual scoped dispatcher50/100%FNFdirectcritical admission, all-school/hit/type/phase controls, preserved original cooldowns, native rank script Load and imbue exclusion, helper cleanup with native world/realm guard and independent/foreign/rank-downgrade controls. Previous Lightning Mastery regression retained. SQL transport/RNG/aura installation remain adapters; delayed and cost/charge paths separate gates.')

print('PASS complete native actor proc lookup with no baseentry, scoped Retaliation entry and native event admission fragments; full existing Retaliation CheckProc/HandleEffectProc; successful melee-only,front/notstunned/self exclusion and counterattack target; complete native AddProcCooldown/IsProcOnCooldown0/999/1000ms/cheat boundaries. Native dispatch/aura ownership transport and counterattack finaldamage remain separate gates. Existing LightningMastery/Focus/Windfury shared assertions retained.')

print('PASS full native actor proc lookup and event gate fragments:7schools/4damaging spellclasses/normalcrit, heal/buff/auto/miss/cast/otherrealm/lower-rank exclusions, preserved40%chance/6secICD/12secAgilitydata, full nativeCooldown0/5999/6000ms; existingRetaliation/Focus/LM regressions retained. Owner-approved periodic damaging ticks included with healing/buff periodic exclusions; RNG/dispatch/aura installation separate.')
