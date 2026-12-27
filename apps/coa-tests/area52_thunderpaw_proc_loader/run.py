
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
records=json.loads((scope/'dependency-records.json').read_text())
import struct
raw=(Path(os.environ['THUNDERPAW_SCOPE'])/'staged/server/Spell.dbc').read_bytes()
magic,n,f,z,pool=struct.unpack_from('<4s4I',raw);assert magic==b'WDBC'
dbc={str(struct.unpack_from('<I',raw,20+i*z)[0]):struct.unpack_from('<'+'I'*f,raw,20+i*z) for i in range(n)}
rank_controls={}
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,ident,rank=map(int,line.split());rank_controls.setdefault(first,[]).append(ident)
for chain in rank_controls.values():
 if any(str(ident) in records for ident in chain):
  for ident in chain:
   if str(ident) not in records:records[str(ident)]={'fields':dbc[str(ident)]}
setup=[]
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
assert len(rows)==52 and all(len(r)==16 for r in rows)
import re
task=Path(os.environ['THUNDERPAW_SCOPE'])
natureSql=(task/'staged/server/empowered-nature.apply.sql').read_text()
natureRow=re.search(r'[(](965986, 0, 0, 0, 0, 0, 4, 1, 2, 0, 0, 0, 0, 100, 0, 0)[)];',natureSql)
assert natureRow
rows.append([value.strip() for value in natureRow[1].split(',')])
setup.append('manager.info[965986].ProcFlags=4;')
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

warrior=(root/'src/server/coa/AscensionHeroWarrior.cpp').read_text();a=warrior.index('        if (info->Id == 46867 || info->Id == 56611 || info->Id == 56612)');b=warrior.index(';',a)+1
code=Path(__file__).with_name('harness.cpp').read_text().replace('@WRECKING@',warrior[a:b])
for key,value in extra.items():code=code.replace('@'+key+'@',value)
for key,value in [('ENUMS',enums),('LOADER',loader),('GATE',gate),('FAMILY',family),('AFFECTED',affected),('SETUP','\n'.join(setup)),('ROWS',sql)]:code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as tmp:
    path=Path(tmp);(path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True,env=dict(os.environ,STORM_RANK_OUTPUT=os.environ.get('STORM_RANK_OUTPUT','/out/thunderpaw-ranks-effective.json')))
print('PASS candidate Electrified100percent/noICD/unlimited-charge ordinary-auto proc hydration, repeat load, both hands and native hit-mask admission; complete native SQL proc hydration/validation/rank loop for all captured rows (exact count asserted), repeat load, real DBC chance/flag fallback and complete native event admission. Improved Stormstrike50/100%cast-only root/replacement paths, rejected helper-hit/unrelated/auto events, recursive authorized-origin interface; StaticShock5/10/15%melee hit eligibility checked. SQL transport, origin ownership service, RNG/cooldown clock and aura execution remain adapters/separate gates; native auto-generation is covered independently.')
