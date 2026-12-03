from pathlib import Path
import subprocess,os,json,tempfile
P=Path(__file__).parent;R=P.parents[2];socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
def rows():return [list(map(int,l.split())) for l in sql('SELECT id,spell_id FROM spell_group ORDER BY id,spell_id;').splitlines()]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
baseline=json.loads((P/'baseline.json').read_text());new=[[1056,731579],[1056,731582],[1056,731583],[2000184,-1056]]
assert all(x not in baseline for x in new)

sql("DROP TABLE IF EXISTS spell_group,spell_group_stack_rules;CREATE TABLE spell_group (id int unsigned NOT NULL DEFAULT '0',spell_id int NOT NULL,PRIMARY KEY(id,spell_id)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='Spell System';CREATE TABLE spell_group_stack_rules(group_id int unsigned NOT NULL DEFAULT '0',stack_rule tinyint NOT NULL DEFAULT '0',description varchar(150) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL DEFAULT '',PRIMARY KEY(group_id)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;")
sql('INSERT INTO spell_group VALUES '+','.join(f'({a},{b})' for a,b in baseline+[[999999,12345]])+';INSERT INTO spell_group_stack_rules VALUES(1056,3,\'Damage Done Buffs\'),(2000184,3,\'Local CoA: only the strongest raid damage percent aura applies\');')
before=rows();rules=sql('SELECT * FROM spell_group_stack_rules ORDER BY group_id;')
def apply():
 current=rows();count=sum(x in current for x in new)
 assert count in [0,4], 'Partial migration requires investigation'
 if count==0:sql((P/'apply.sql.txt').read_text())
apply();applied=rows();assert applied==sorted(before+new);apply();assert rows()==applied

def check(group,path):
 assert group not in path
 for g,child in applied:
  if g==group and child<0:check(-child,path+[group])
for g in [1052,1053,1056,2000184]:check(g,[])
s=(R/'src/server/game/Spells/SpellMgr.cpp').read_text();fn=block(s,'void SpellMgr::GetSetOfSpellsInSpellGroup(SpellGroup group_id, std::set<uint32>& foundSpells,')
code='''#include <cassert>\n#include <cstdint>\n#include <cstdlib>\n#include <map>\n#include <set>\nusing uint32=std::uint32_t;using SpellGroup=int;using SpellGroupSpellMap=std::multimap<int,int>;using SpellGroupSpellMapBounds=std::pair<SpellGroupSpellMap::const_iterator,SpellGroupSpellMap::const_iterator>;struct SpellMgr{SpellGroupSpellMap data;auto GetSpellGroupSpellMapBounds(int id)const{return data.equal_range(id);}void GetSetOfSpellsInSpellGroup(SpellGroup,std::set<uint32>&,std::set<SpellGroup>&)const;};\n'''+fn+'\nint main(){SpellMgr m;m.data={'+','.join('{'+str(a)+','+str(b)+'}' for a,b in applied)+'};std::set<uint32>found;std::set<SpellGroup>used;m.GetSetOfSpellsInSpellGroup(2000184,found,used);std::set<uint32>expected={'+','.join(str(i) for i in sorted({b for a,b in applied if b>0 and a!=999999}))+'};assert(found==expected);auto saved=found;m.GetSetOfSpellsInSpellGroup(2000184,found,used);assert(found==saved);}'
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
assert rows()==applied;sql((P/'rollback.sql.txt').read_text());assert rows()==before;assert sql('SELECT * FROM spell_group_stack_rules ORDER BY group_id;')==rules
print('PASS exactschema four-row raid group apply/repeatguard/rollback, preserved originals/rules/unrelated row, cycle rejection and full native recursive group flattening from actual SQL output. No live mutation.')
