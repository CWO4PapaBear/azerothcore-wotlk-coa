from pathlib import Path
import os,re,subprocess
r=Path(__file__).resolve().parents[3]
db=(r/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
pet=(r/'src/server/game/Entities/Pet/Pet.cpp').read_text()
body=pet[pet.index('void Pet::DeleteFromDB('):pet.index('void Pet::setDeathState(')]
identifiers=re.findall(r'GetPreparedStatement\((CHAR_\w+)\)',body)
assert len(identifiers)==5
queries=[]
for ident in identifiers:
 m=re.search(r'PrepareStatement\('+ident+r',\s*"([^"]+)",\s*(CONNECTION_\w+)\)',db)
 assert m and m[2]=='CONNECTION_ASYNC',ident
 queries.append(m[1].replace('?', '900001')+';')
def sql(text,check=True):
 return subprocess.run(['mysql','-uroot','--socket='+os.environ['STEWARD_FIXTURE_SOCKET'],'-BN','--raw','fixture'],input=text,text=True,capture_output=True,check=check)
tables=['character_pet','character_pet_declinedname','pet_aura','pet_spell','pet_spell_cooldown']
for table in tables:
 base=(r/('data/sql/base/db_characters/'+table+'.sql')).read_text()
 start=base.index('CREATE TABLE');end=base.index(';',start)
 sql('DROP TABLE IF EXISTS '+table+';'+base[start:end+1])
sql("INSERT INTO character_pet(id,owner,entry,curhealth) VALUES(900001,900010,2178,0),(900002,900011,2031,100);"
 "INSERT INTO character_pet_declinedname(id,owner) VALUES(900001,900010),(900002,900011);"
 "INSERT INTO pet_spell(guid,spell,active) VALUES(900001,2649,193),(900002,2649,193);"
 "INSERT INTO pet_spell_cooldown(guid,spell,time) VALUES(900001,2649,1),(900002,2649,1);")
columns=sql('SHOW COLUMNS FROM pet_aura;').stdout
assert columns
sql('INSERT INTO pet_aura(guid,casterGuid,spell,effectMask,recalculateMask,stackCount,amount0,amount1,amount2,base_amount0,base_amount1,base_amount2,maxDuration,remainTime,remainCharges) VALUES(900001,900010,109980,1,0,1,0,0,0,0,0,0,100,100,0),(900002,900011,109980,1,0,1,0,0,0,0,0,0,100,100,0);')
def counts():return [sql('SELECT COUNT(*) FROM '+t+';').stdout.strip() for t in tables]
assert counts()==['2']*5
delete=''.join(queries)
failed=sql('START TRANSACTION;'+delete+'INSERT INTO pet_spell(guid,spell,active) VALUES(900002,2649,193);COMMIT;',False)
assert failed.returncode and '1062' in failed.stderr
assert counts()==['2']*5
sql('START TRANSACTION;'+delete+'COMMIT;');assert counts()==['1']*5
sql('START TRANSACTION;'+delete+'COMMIT;');assert counts()==['1']*5
assert sql('SELECT id,owner FROM character_pet;').stdout.strip()=='900002\t900011'
print('PASS exact native deletion SQL: all five pet tables, saved dead pet, transaction rollback on failure, repeat safety and other-owner preservation; ASYNC registration checked. No live data exported.')
