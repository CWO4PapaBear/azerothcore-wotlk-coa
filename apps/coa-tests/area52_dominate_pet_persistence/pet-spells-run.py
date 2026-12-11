from pathlib import Path
import subprocess,tempfile,re,os
root=Path(__file__).resolve().parents[3];here=Path(__file__).parent
s=(root/'src/server/game/Entities/Pet/Pet.cpp').read_text();a=s.index('void Pet::_SaveSpells(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
method=s[a:b]
a=s.index('void Pet::_SaveSpellCooldowns(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
cooldown=s[a:b]
db=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text();queries={}
ids=['CHAR_DEL_PET_SPELLS','CHAR_INS_PET_SPELL','CHAR_DEL_PET_SPELL_COOLDOWNS','CHAR_INS_PET_SPELL_COOLDOWN']
for ident in ids:
 m=re.search(r'PrepareStatement\('+ident+r',\s*"([^"]+)",\s*(CONNECTION_\w+)\)',db);assert m and m[2]=='CONNECTION_ASYNC';queries[ident]=m[1]
code=r'''
#include <cassert>
#include <map>
#include <vector>
#include <string>
#include <iostream>
#include <memory>
#include <ctime>
using uint32=unsigned;constexpr int CHAR_DEL_PET_SPELL_COOLDOWNS=2,CHAR_INS_PET_SPELL_COOLDOWN=3,IN_MILLISECONDS=1000;constexpr uint32 infinityCooldownDelayCheck=100000;
namespace GameTime{struct Time{int value;int count(){return value;}};Time GetGameTime(){return {1700000000};}Time GetGameTimeMS(){return {100000};}}
struct Cooldown{uint32 end,category;};using CreatureSpellCooldowns=std::map<int,Cooldown>;
constexpr int CHAR_DEL_PET_SPELLS=0,CHAR_INS_PET_SPELL=1,PETSPELL_FAMILY=1,PETSPELL_REMOVED=2,PETSPELL_UNCHANGED=0;
struct CharacterDatabasePreparedStatement{int id;std::vector<int>v;void SetData(unsigned n,int value){if(v.size()<=n)v.resize(n+1);v[n]=value;}};
struct Database{CharacterDatabasePreparedStatement*GetPreparedStatement(int id){return new CharacterDatabasePreparedStatement{id,{}};}}CharacterDatabase;
struct Transaction{std::vector<std::unique_ptr<CharacterDatabasePreparedStatement>>rows;void Append(CharacterDatabasePreparedStatement*p){rows.emplace_back(p);}};using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct PetSpell{int type=0,state=0,active=0;};using PetSpellMap=std::map<int,PetSpell>;
struct Charm{int GetPetNumber(){return 900001;}}charm;
struct Pet{Charm*m_charmInfo=&charm;PetSpellMap m_spells;CreatureSpellCooldowns m_CreatureSpellCooldowns;void _SaveSpells(CharacterDatabaseTransaction);void _SaveSpellCooldowns(CharacterDatabaseTransaction);};
@METHOD@
@COOLDOWN@
int main(){Pet p;p.m_spells={{2649,{0,1,193}},{17253,{0,0,129}},{99901,{1,0,129}},{99902,{0,2,129}}};auto t=std::make_shared<Transaction>();p._SaveSpells(t);assert(t->rows.size()==3&&p.m_spells.count(99902)==0&&p.m_spells.at(2649).state==PETSPELL_UNCHANGED);p.m_CreatureSpellCooldowns={{2649,{105000,42}},{17253,{101000,43}},{99903,{200001,44}}};p._SaveSpellCooldowns(t);assert(p.m_CreatureSpellCooldowns.count(17253)==0&&t->rows.size()==5);for(auto const&row:t->rows){std::cout<<row->id;for(int v:row->v)std::cout<<'\t'<<v;std::cout<<'\n';}}
'''.replace('@METHOD@',method).replace('@COOLDOWN@',cooldown)
socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 rows=subprocess.check_output([str(p/'check')],text=True).splitlines();statements=[]
 for row in rows:
  data=list(map(int,row.split('\t')));query=queries[ids[data[0]]]
  for value in data[1:]:query=query.replace('?',str(value),1)
  assert '?' not in query;statements.append(query+';')
 sql('DELETE FROM pet_spell;INSERT INTO pet_spell VALUES(900001,777,129),(900002,888,129);START TRANSACTION;'+''.join(statements)+'COMMIT;')
 expected='900001\t2649\t193\n900001\t17253\t129\n900002\t888\t129\n'
 assert sql('SELECT guid,spell,active FROM pet_spell ORDER BY guid,spell;')==expected
 sql('START TRANSACTION;'+''.join(statements)+'COMMIT;');assert sql('SELECT guid,spell,active FROM pet_spell ORDER BY guid,spell;')==expected
 assert sql('SELECT guid,spell,category,time FROM pet_spell_cooldown ORDER BY guid,spell;')=='900001\t2649\t42\t1700000005\n'
print('PASS actual Pet::_SaveSpells native whole-book rewrite through ASYNC-registered prepared SQL: new/unchanged spells persist, family passives/removed spells excluded, recycled-number stale rows removed, other pet untouched, repeated save stable. Exact MySQL schema comes from companion pet-persistence fixture; run after it in the same isolated database.')
