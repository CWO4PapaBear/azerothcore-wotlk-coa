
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
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
enums='\n'.join(function(header,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
shared=(root/'src/server/shared/SharedDefines.h').read_text();enums+=function(shared,'enum Classes')+';'
loader=function(mgr,'void SpellMgr::LoadSpellProcs(')
loader=loader[loader.index('    do\n'):loader.index('    } while (result->NextRow());')+len('    } while (result->NextRow());')]
gate=function(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')
family=function(mgr,'bool IsValidSpellProcFamily(')
affected=function((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected(')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for key,record in records.items():
    r=record['fields'];setup.append('{auto& info=manager.info['+key+'];info.Id='+key+';info.ProcFlags='+str(r[34])+';info.ProcChance='+str(r[35])+';info.ProcCharges='+str(r[36])+';info.ManaCost='+str(r[42])+';info.ManaCostPercentage='+str(r[204])+';info.SpellFamilyName='+str(r[208])+';info.SpellFamilyFlags=flag96('+','.join(map(str,r[209:212]))+');')
    for i in range(3):setup.append(f'info.Effects[{i}]={{{r[71+i]},{r[95+i]}}};')
    setup.append('info.first=&info;}')
chains={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    first,spell,rank=map(int,line.split());chains.setdefault(first,[]).append(spell)
for first,chain in chains.items():
    selected=[x for x in chain if str(x) in records]
    if not selected:continue
    assert len(selected)==len(chain) and str(first) in records
    for i,spell in enumerate(selected):setup.append(f'manager.info[{spell}].first=&manager.info[{first}];'+(f'manager.info[{spell}].next=&manager.info[{selected[i+1]}];' if i+1<len(selected) else ''))
rows=[line.split('\t') for line in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines()]
assert len(rows)==35 and all(len(r)==16 for r in rows)
sql='\n'.join('query.rows.push_back({'+','.join('Field{'+str(float(v))+'}' for v in row)+'});' for row in rows)

reader=(root/'src/server/shared/DataStores/ClientDBC.h').read_text();reader='\n'.join(line for line in reader.splitlines() if not line.startswith('#include "'))
impl=(root/'src/server/shared/DataStores/ClientDBC.cpp').read_text();impl='\n'.join(line for line in impl.splitlines() if not line.startswith('#include "'))
native_ranks='\n'.join(function(mgr,signature) for signature in ['void SpellMgr::UnloadSpellInfoChains(', 'void SpellMgr::LoadSpellTalentRanks(', 'std::vector<std::vector<uint32>> SpellMgr::LoadClientSpellRankChains(', 'void SpellMgr::LoadSpellRanks('])
rank_sql=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    values=line.split();rank_sql.append('rankQuery.rows.push_back({'+','.join('Field{'+v+'}' for v in values)+'});')
bonus_lookup=function(mgr,'SpellBonusEntry const* SpellMgr::GetSpellBonusData(')
bonus_rows=[]
for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines():
    values=line.split('\t');bonus_rows.append('manager.mSpellBonusMap['+values[0]+']={'+','.join(str(float(value))+'f' for value in values[1:5])+'};')
extra={'READER':reader+'\n'+impl,'NATIVE_RANKS':native_ranks,'RANK_ROWS':'\n'.join(rank_sql),'SCOPE_IDS':','.join(records),'BONUS_LOOKUP':bonus_lookup,'BONUS_ROWS':'\n'.join(bonus_rows)}

code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in extra.items():code=code.replace('@'+key+'@',value)
for key,value in [('ENUMS',enums),('LOADER',loader),('GATE',gate),('FAMILY',family),('AFFECTED',affected),('SETUP','\n'.join(setup)),('ROWS',sql)]:code=code.replace('@'+key+'@',value)

import re
auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();trigger_gate=function(auras,'if (Spell const* spell = eventInfo.GetProcSpell())')
spread=function((root/'src/server/coa/AscensionWildcardBloodbath.cpp').read_text(),'void SpreadDamage(')
defs=shared+(root/'src/server/game/Spells/SpellDefines.h').read_text()+header
constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)[1],0) for name in ['SPELL_ATTR3_CAN_PROC_FROM_PROCS','SPELL_ATTR3_NOT_A_PROC']}
code=code.replace('struct SpellInfo {','struct SpellInfo {uint32 attrs3=0;bool HasAttribute(uint32 flag)const{return attrs3&flag;}')
code=code.replace('struct ProcEventInfo {','struct Spell;\nstruct ProcEventInfo {Spell const* procSpell=nullptr;Spell const* GetProcSpell()const{return procSpell;}')
new=r"""
@CONSTANTS@
struct Spell{SpellInfo const* info;SpellInfo const* aura=nullptr;bool triggered=false;void* m_CastItem=nullptr;SpellInfo const* GetSpellInfo()const{return info;}SpellInfo const* GetTriggeredByAuraSpellInfo()const{return aura;}bool IsTriggered()const{return triggered;}};
struct TriggerAura{SpellInfo const* m_spellInfo;SpellInfo const* GetSpellInfo()const{return m_spellInfo;}int Allowed(ProcEventInfo& eventInfo,SpellProcEntry const* procEntry){@GATE@ return 1;}};
struct AuraEffect{int ticks=5;int GetTotalTicks()const{return ticks;}};
@SPREAD@
""".replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+'u;\n' for name,value in constants.items())).replace('@GATE@',trigger_gate).replace('@SPREAD@',spread)
pos=code.index('int main()');code=code[:pos]+new+code[pos:]
bath=records['954814']['fields'];assert bath[7]&constants['SPELL_ATTR3_CAN_PROC_FROM_PROCS'] and bath[116:118]==[954815,954816]
for spell in [50783,20647,20240,7384,86359,978840,978826]:assert str(spell) in records
tests=r"""
{auto const& proc=manager.procs.at(954814);assert(proc.SchoolMask==1&&proc.ProcFlags==PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS&&proc.SpellTypeMask==PROC_SPELL_TYPE_DAMAGE&&proc.SpellPhaseMask==PROC_SPELL_PHASE_HIT&&proc.HitMask==(PROC_HIT_NORMAL|PROC_HIT_CRITICAL)&&proc.Chance==100&&proc.Cooldown.count()==0);
SpellInfo auraInfo=*manager.GetSpellInfo(954814);auraInfo.attrs3=@AURA_ATTRS@;TriggerAura aura{&auraInfo};ProcEventInfo hit;hit.actor=&actor;hit.target=&target;hit.flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS;hit.type=PROC_SPELL_TYPE_DAMAGE;hit.phase=PROC_SPELL_PHASE_HIT;hit.school=1;hit.hit=PROC_HIT_NORMAL;
for(uint32 id:{50783u,20647u,20240u,7384u,86359u}){hit.info=manager.GetSpellInfo(id);Spell source{hit.info,nullptr,true,nullptr};hit.procSpell=&source;assert(manager.CanSpellTriggerProcOnEvent(proc,hit)&&aura.Allowed(hit,&proc));source.aura=&auraInfo;assert(!aura.Allowed(hit,&proc));source.aura=nullptr;source.triggered=false;assert(aura.Allowed(hit,&proc));}
hit.procSpell=nullptr;for(uint32 flag:{uint32(PROC_FLAG_DONE_MELEE_AUTO_ATTACK),uint32(PROC_FLAG_DONE_RANGED_AUTO_ATTACK),uint32(PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS),uint32(PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG),uint32(PROC_FLAG_DONE_PERIODIC)}){hit.flags=flag;assert(!manager.CanSpellTriggerProcOnEvent(proc,hit));}hit.flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS;
for(uint32 school:{2u,4u,8u,16u,32u,64u}){hit.school=school;assert(!manager.CanSpellTriggerProcOnEvent(proc,hit));}hit.school=1;hit.type=PROC_SPELL_TYPE_HEAL;assert(!manager.CanSpellTriggerProcOnEvent(proc,hit));hit.type=PROC_SPELL_TYPE_DAMAGE;hit.phase=PROC_SPELL_PHASE_CAST;assert(!manager.CanSpellTriggerProcOnEvent(proc,hit));hit.phase=PROC_SPELL_PHASE_HIT;for(uint32 result:{uint32(PROC_HIT_MISS),uint32(PROC_HIT_DODGE),uint32(PROC_HIT_PARRY),uint32(PROC_HIT_IMMUNE)}){hit.hit=result;assert(!manager.CanSpellTriggerProcOnEvent(proc,hit));}
auto const* bonus=manager.GetSpellBonusData(954815);assert(bonus&&std::abs(bonus->ap_dot_bonus-.026f)<.000001f);for(int ap:{0,1000,5000,10000}){int total=50+int(ap*bonus->ap_dot_bonus),amount=total;AuraEffect effect;bool recalc=true;SpreadDamage(&effect,amount,recalc);assert(amount==total/5&&!recalc);}AuraEffect zero;zero.ticks=0;int amount=100;bool recalc=true;SpreadDamage(&zero,amount,recalc);assert(amount==100&&!recalc);
}
""".replace('@AURA_ATTRS@',str(bath[7]))
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True,env=dict(os.environ,STORM_RANK_OUTPUT=os.environ.get('STORM_RANK_OUTPUT','/results/ranks-effective-'+os.environ['STORM_REALM']+'.json')))
print('PASS complete native SQL proc hydration/validation/rank loop for all captured rows (exact count asserted), repeat load, real DBC chance/flag fallback and complete native event admission. Improved Stormstrike50/100%cast-only root/replacement paths, rejected helper-hit/unrelated/auto events, recursive authorized-origin interface; StaticShock5/10/15%melee hit eligibility checked. SQL transport, origin ownership service, RNG/cooldown clock and aura execution remain adapters/separate gates; native auto-generation is covered independently.')

print('PASS Bloodbath native SQLload/fullCanSpellTriggerProcOnEvent plus modern native triggered-spell gate:physicalmeleespecial100%normal/crit,actualCAN_PROC_FROM_PROCS permits Slam/Execute/Retaliation/Overpower/Leap helpers and rejects own-aura recursion; auto/ranged/magic/Nature/periodic/heal/cast/miss exclusions. ActualSQL2.6%APdot coefficient lookup and nativeSpreadDamage5tick division pass. Event flag production/casterdispatch/final periodic APapplication and slow/refresh remain separate gates; legacyprocEx flags are not the modern admission gate.')
