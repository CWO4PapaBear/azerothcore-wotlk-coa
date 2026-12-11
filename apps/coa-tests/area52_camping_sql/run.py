from pathlib import Path
import os,subprocess,json,hashlib,re
root=Path(__file__).resolve().parents[3]
o=Path(os.environ['CAMPING_TASK'])
def sql(q,check=True):
    result=subprocess.run(['mysql','-uroot','--socket='+os.environ['STEWARD_FIXTURE_SOCKET'],'-BN','--raw','fixture'],input=q,text=True,capture_output=True)
    if check and result.returncode:raise RuntimeError('Isolated fixture: '+result.stderr)
    return result
tables={'gameobject_template':('entry','entry IN (29784,9500200,9500201,9500202,9500203,9500204,9500205,1999800,1999801,1999802,1999803,1999804,1999805)'), 'creature_template':('entry','entry IN (12999,1999820,1999821)'), 'creature_template_model':('CreatureID,Idx','CreatureID IN (1999820,1999821)'), 'npc_vendor':('entry,slot,item,ExtendedCost','entry IN (1999820,1999821)'), 'item_template':('entry','entry IN (62036,17063)')}
for t in tables:sql((o/'fixture'/f'{t}.sql').read_text())
queries=[];signatures=[]
for t,(keys,where) in tables.items():
    cols=','.join('`'+line.split('\t')[0]+'`' for line in sql('SHOW COLUMNS FROM '+t).stdout.splitlines())
    keys=','.join('`'+k+'`' for k in keys.split(','))
    queries.append(f'SELECT JSON_ARRAY({cols}) FROM {t} WHERE {where} ORDER BY {keys};')
    signatures.append(f"SELECT SHA2(COALESCE(GROUP_CONCAT(CAST(JSON_ARRAY({cols}) AS CHAR) ORDER BY {keys} SEPARATOR ''),''),256) FROM {t} WHERE {where}")
query='\n'.join(queries)
def hashes():return [sql('SET SESSION group_concat_max_len=1000000;'+q).stdout.strip() for q in signatures]
def guard(expected):
    text='SET SESSION group_concat_max_len=1000000;\nCREATE TEMPORARY TABLE camping_guard (id INT PRIMARY KEY);\nINSERT INTO camping_guard VALUES(1);\n'
    for q,h in zip(signatures,expected):text+=f"INSERT INTO camping_guard SELECT 1 WHERE ({q}) <> '{h}';\n"
    return text+'DROP TEMPORARY TABLE camping_guard;\n'
before=sql(query).stdout;before_hash=hashes()
migrations=sorted((root/'data/sql/updates/pending_db_world').glob('*coa_camping*.sql'))
assert len(migrations)==4
body='\n'.join(f.read_text() for f in migrations)+(o.parent/'accuria-no-vendor-20261207/apply.sql').read_text()
apply=guard(before_hash)+body
sql('START TRANSACTION;'+apply+'COMMIT;')
after=sql(query).stdout;after_hash=hashes()
assert sql('SELECT SellPrice FROM item_template WHERE entry=62036').stdout.strip()=='0'
assert sql('SELECT COUNT(*) FROM gameobject_template WHERE entry BETWEEN 1999800 AND 1999805').stdout.strip()=='6'
assert sql('SELECT COUNT(*) FROM npc_vendor').stdout.strip()=='18'
assert sql('SELECT size FROM gameobject_template WHERE entry=1999802').stdout.strip()=='1'
assert sql('SELECT name FROM gameobject_template WHERE entry=9500200').stdout.strip()=='Ethereal Containment Cylinder'
rollback=guard(after_hash)+'''DELETE FROM npc_vendor WHERE entry IN (1999820,1999821);
DELETE FROM creature_template_model WHERE CreatureID IN (1999820,1999821);
DELETE FROM creature_template WHERE entry IN (1999820,1999821);
DELETE FROM gameobject_template WHERE entry IN (1999800,1999801,1999802,1999803,1999804,1999805);
'''+(o.parent/'accuria-no-vendor-20261207/rollback.sql').read_text()
sql('START TRANSACTION;'+rollback+'COMMIT;');assert sql(query).stdout==before
sql("UPDATE item_template SET SellPrice=1 WHERE entry=62036;")
assert sql('START TRANSACTION;'+apply+'COMMIT;',False).returncode!=0
sql('UPDATE item_template SET SellPrice=15974 WHERE entry=62036;')
sql('START TRANSACTION;'+apply+'COMMIT;')
sql('UPDATE gameobject_template SET size=2 WHERE entry=1999802;')
assert sql('START TRANSACTION;'+rollback+'COMMIT;',False).returncode!=0
assert sql('SELECT COUNT(*) FROM npc_vendor').stdout.strip()=='18'
sql('UPDATE gameobject_template SET size=1 WHERE entry=1999802;')
sql('START TRANSACTION;'+rollback+'COMMIT;');assert sql(query).stdout==before
(o/'apply.sql').write_text(apply);(o/'rollback.sql').write_text(rollback)
(o/'sql-evidence.json').write_text(json.dumps({'query':query,'before_rows_sha256':hashlib.sha256(before.encode()).hexdigest(),'after_rows_sha256':hashlib.sha256(after.encode()).hexdigest(),'rollback_rows_sha256':hashlib.sha256(before.encode()).hexdigest(),'checks':['apply','rollback byte equality','ring zero','Ethereal preservation','six props','18 vendor rows','final tent scale','apply drift rejection','rollback drift rejection'],'status':'passed'},indent=2))
print('PASS isolated exact-schema camping/Accuria apply, guarded rollback and drift rejection')
sql((o/'fixture/persistence.sql').read_text())
sql("INSERT INTO characters(guid,account,name,taximask,innTriggerId) VALUES(900010,900010,'Fixture','',0); INSERT INTO item_instance(guid,itemEntry,owner_guid,count,enchantments) VALUES(900001,2447,900010,1,''),(900002,765,900010,3,''); INSERT INTO character_inventory(guid,bag,slot,item) VALUES(900010,0,23,900001),(900010,0,24,900002);")
source=(root/'modules/mod-coa-camping/src/CoACamping.cpp').read_text()
section=source[source.index('bool PayContribution('):source.index('void Contribute(')]
strings=re.findall(r'transaction->Append\("([^"\n]+)"',section)
assert len(strings)==7,strings
def spend(second_count):
    q=strings[0]+';'+strings[1]+';'
    for spent,guid,count in [(1,900001,1),(1,900002,second_count)]:
        q+=strings[2].format(spent,guid,900010,count)+';'+strings[3]+';'
        if spent==count:q+=strings[4].format(900010,guid)+';'+strings[5].format(guid,900010)+';'
    q+="REPLACE INTO character_settings(guid,source,data) VALUES(900010,'core.coa.camping','4600 0 ');"+strings[6]+';'
    return q
failed=sql('START TRANSACTION;'+spend(99)+'COMMIT;',False)
assert failed.returncode!=0
assert sql('SELECT guid,count FROM item_instance ORDER BY guid').stdout=='900001\t1\n900002\t3\n'
assert sql('SELECT COUNT(*) FROM character_settings').stdout.strip()=='0'
sql('START TRANSACTION;'+spend(3)+'COMMIT;')
assert sql('SELECT guid,count FROM item_instance ORDER BY guid').stdout=='900002\t2\n'
assert sql('SELECT item FROM character_inventory').stdout.strip()=='900002'
assert sql("SELECT data FROM character_settings WHERE source='core.coa.camping'").stdout.strip()=='4600 0'
tent=source[source.index('void RewardTent('):source.index('void SuppressConflictingRewards(')]
q=re.search(r'transaction->Append\("(UPDATE characters[^"\n]+)"',tent)[1].format(500,900010)+';'
assert sql('START TRANSACTION;'+q+'INSERT INTO characters(guid,account,name) VALUES(900010,900010,\'Fixture\');COMMIT;',False).returncode!=0
assert sql('SELECT rest_bonus FROM characters WHERE guid=900010').stdout.strip()=='0'
sql('START TRANSACTION;'+q+"REPLACE INTO character_settings(guid,source,data) VALUES(900010,'core.coa.camping','4600 0 0 0 4600 0 ');COMMIT;")
assert sql('SELECT rest_bonus FROM characters WHERE guid=900010').stdout.strip()=='500'
print('PASS exact production debit SQL on deployed character schemas: partial-stack and consumed-stack updates, stale-count rollback, settings atomicity; tent save rollback and commit. Synthetic identities only.')
