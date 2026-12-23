
from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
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
marker='    if (AscensionFreePick::Applies(actor) && (spellId == 47258'
scoped=function(mgr,marker) if marker in mgr else ''
charge_marker='    if (AscensionFreePick::Applies(actor) && (spellId == 54274'
if charge_marker in mgr:scoped=function(mgr,charge_marker)+scoped
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for key,record in records.items():
    r=record['fields'];setup.append('{auto& info=manager.info['+key+'];info.Id='+key+';info.ProcFlags='+str(r[34])+';info.ProcChance='+str(r[35])+';info.ProcCharges='+str(r[36])+';info.ManaCost='+str(r[42])+';info.ManaCostPercentage='+str(r[204])+';info.SpellFamilyName='+str(r[208])+';info.SpellFamilyFlags=flag96('+','.join(map(str,r[209:212]))+');')
    for i in range(3):setup.append(f'info.Effects[{i}]={{{r[71+i]},{r[95+i]}}};')
    setup.append('info.first=&info;}')
observed=json.loads((scope/'benediction-configured-metadata.json').read_text())['observed']
benedictionMetadata='\n'.join('manager.info['+str(row['id'])+'].ProcFlags='+str(row['flags'])+';manager.info['+str(row['id'])+'].ProcChance='+str(row['chance'])+';' for row in observed)
wardSource=(root/'src/server/coa/Area52Shadowseer.inc').read_text()
wardBranch=function(wardSource,'        if (info->Id == 6346)')
benedictionMetadata+='\n{auto* info=&manager.info.at(6346);'+wardBranch+'}'

chains={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    first,spell,rank=map(int,line.split());chains.setdefault(first,[]).append(spell)
for first,chain in chains.items():
    selected=[x for x in chain if str(x) in records]
    if not selected:continue
    assert len(selected)==len(chain) and str(first) in records
    for i,spell in enumerate(selected):setup.append(f'manager.info[{spell}].first=&manager.info[{first}];'+(f'manager.info[{spell}].next=&manager.info[{selected[i+1]}];' if i+1<len(selected) else ''))
rows=[line.split('\t') for line in (scope/'sql'/'proc.tsv').read_text().splitlines()]
rows.append(list(map(str,[965738,0,6,8192,0,0,65536,1,1,0,0,3,0,100,0,1])))
rows.append(list(map(str,[-15259,0,6,8421376,524288,64,327680,1,2,0,2,5,0,0,0,0])))
assert len(rows)==29 and all(len(r)==16 for r in rows)
sql='\n'.join('query.rows.push_back({'+','.join('Field{'+str(float(v))+'}' for v in row)+'});' for row in rows)

reader=(root/'src/server/shared/DataStores/ClientDBC.h').read_text();reader='\n'.join(line for line in reader.splitlines() if not line.startswith('#include "'))
impl=(root/'src/server/shared/DataStores/ClientDBC.cpp').read_text();impl='\n'.join(line for line in impl.splitlines() if not line.startswith('#include "'))
native_ranks='\n'.join(function(mgr,signature) for signature in ['void SpellMgr::UnloadSpellInfoChains(', 'void SpellMgr::LoadSpellTalentRanks(', 'std::vector<std::vector<uint32>> SpellMgr::LoadClientSpellRankChains(', 'void SpellMgr::LoadSpellRanks('])
rank_sql=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
    values=line.split();rank_sql.append('rankQuery.rows.push_back({'+','.join('Field{'+v+'}' for v in values)+'});')
bonus_lookup=function(mgr,'SpellBonusEntry const* SpellMgr::GetSpellBonusData(')
bonus_rows=[]
for line in (scope/'sql'/'bonus.tsv').read_text().splitlines():
    values=line.split('\t');bonus_rows.append('manager.mSpellBonusMap['+values[0]+']={'+','.join(str(float(value))+'f' for value in values[1:5])+'};')
extra={'READER':reader+'\n'+impl,'NATIVE_RANKS':native_ranks,'RANK_ROWS':'\n'.join(rank_sql),'SCOPE_IDS':','.join(records),'BONUS_LOOKUP':bonus_lookup,'BONUS_ROWS':'\n'.join(bonus_rows)}

aura_defines=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
enums+=function(aura_defines,'enum AuraType')+';'
auto=loader_source=function(mgr,'void SpellMgr::LoadSpellProcs(')
auto=function(auto[auto.index('    for (SpellInfo const* spellInfo : mSpellInfoMap)'):], '    for (SpellInfo const* spellInfo : mSpellInfoMap)')
trigger_data=function(mgr[mgr.index('bool InitTriggerAuraData()\n{'):],'bool InitTriggerAuraData()')
extra['AUTO']=auto;extra['TRIGGER_DATA']=trigger_data
reachLookup=function(mgr,'    if (spellId == 817323 && AscensionFreePick::Enabled() && GetSpellInfo(spellId))')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SCOPED@',scoped).replace('@BENEDICTION_METADATA@',benedictionMetadata)
code=code.replace('@REACH_LOOKUP@',reachLookup)
for key,value in extra.items():code=code.replace('@'+key+'@',value)
for key,value in [('ENUMS',enums),('LOADER',loader),('GATE',gate),('FAMILY',family),('AFFECTED',affected),('SETUP','\n'.join(setup)),('ROWS',sql)]:code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    expectedRanks=(scope/'ranks-effective-shadowseer.json').read_bytes()
    observedRanks=path/'native-ranks.json'
    subprocess.run([str(path/'test')],check=True,env=dict(os.environ,STORM_RANK_OUTPUT=str(observedRanks)))
    if json.loads(observedRanks.read_text())!=json.loads(expectedRanks):
        (scope/'ranks-expanded-candidate.json').write_bytes(observedRanks.read_bytes())
    assert json.loads(observedRanks.read_text())==json.loads(expectedRanks)
    assert (scope/'ranks-effective-shadowseer.json').read_bytes()==expectedRanks

print('PASS ShadowReach native GetSpellProcEntry33percent/15sec HIT damage normalcritical/effect0disabled, whole native CanSpellTriggerProcOnEvent: >20yd direct magic positive-only, physical/periodic/miss/absorb/zero/heal/wrongmode/null/invalidtarget boundaries; current798nativeproc/rank/default loader andall priorcontrols retained. Generic worldtarget/distance/damage adapters explicitly varied, shared Aura procchance/cooldown/trigger execution andnativeperiodicpayload separately recorded.')
