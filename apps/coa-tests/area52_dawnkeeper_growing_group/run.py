from pathlib import Path
import os,json,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();header=(root/'src/server/game/Spells/SpellMgr.h').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());assert records['977990']['fields'][95]==87 and records['977990']['fields'][110]==1 and records['977990']['fields'][80]+1-2**32==-10
members=[int(line.split()[1]) for line in (scope/'sql/all_groups.tsv').read_text().splitlines() if int(line.split()[0])==1095];assert members==[14893,16177];assert '1095\t4' in (scope/'sql/group_rules.tsv').read_text()
sql=(root/'data/sql/updates/pending_db_world/rev_2026_12_23_01_dawnkeeper_growing_nonstack.sql').read_text();assert 'VALUES (1095, 977990)' in sql
roots={id:first for line in (scope/'spell-ranks.tsv').read_text().splitlines() if (parts:=line.split()) for first,id,rank in [map(int,parts)]};setup=[]
raw=(scope/'dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
for id in [14893,15357,15359,16177,16236,16237,977990,871]:
 setup.append('manager.rows['+str(id)+']={'+str(id)+','+str(roots.get(id,id))+'};')
 if id!=871:
  r=rows[id];assert r[95]==87 and r[110]==1
for id in members+[977990]:setup.append('manager.mSpellSpellGroup.emplace('+str(id)+',1095);manager.mSpellGroupSpell.emplace(1095,'+str(id)+');')
functions='\n'.join(block(mgr,k) for k in ['SpellSpellGroupMapBounds SpellMgr::GetSpellSpellGroupMapBounds(','bool SpellMgr::IsSpellMemberOfSpellGroup(','SpellGroupSpellMapBounds SpellMgr::GetSpellGroupSpellMapBounds(','SpellGroupStackRule SpellMgr::GetSpellGroupStackRule(','SpellGroupStackRule SpellMgr::CheckSpellGroupStackRules('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUM@',block(header,'enum SpellGroupStackRule')+';').replace('@MANAGER@',functions).replace('@HIGHEST@',block(unit,'bool Unit::IsHighestExclusiveAuraEffect(')).replace('@DISPOSITION@',block(aura,'    switch (sSpellMgr->CheckSpellGroupStackRules(m_spellInfo, existingSpellInfo))')).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native spell group membership/rank-root/highest resolver and Unit IsHighestExclusiveAuraEffect plus exact Aura CanStackWith group switch: Growing10% non-stacks with all3Inspiration/all3AncestralFortitude ranks, stronger removesweaker/equal isexclusive/weaker rejected, differentcasters covered by same shared group, unrelated ShieldWall retained. SQL membership seeded from captured rows+staged migration; full loader/remaining Aura CanStackWith branches and storage adapted.')
