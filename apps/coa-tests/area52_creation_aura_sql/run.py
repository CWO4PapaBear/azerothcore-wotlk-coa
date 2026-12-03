from pathlib import Path
import json,os,subprocess,time,uuid,hashlib
T=Path(os.environ['AREA52_AURA_FIXTURE'])
name='area52-aura-fixture-'+uuid.uuid4().hex[:8]
def run(args,**kw):return subprocess.run(args,check=True,text=True,capture_output=True,**kw)
def sql(s,check=True):
 p=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-BN','fixture'],input=s,text=True,capture_output=True)
 if check and p.returncode:raise RuntimeError(p.stderr)
 return p
run(['docker','run','-d','--name',name,'--network','none','--memory','1g','--tmpfs','/var/lib/mysql:rw','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','mysql:8.4'])
try:
 for i in range(60):
  p=subprocess.run(['docker','exec',name,'mysqladmin','-h127.0.0.1','-uroot','ping'],capture_output=True)
  if not p.returncode:break
  time.sleep(1)
 else:raise RuntimeError('Disposable database unavailable')
 run(['docker','exec',name,'mysql','-uroot','-e','CREATE DATABASE fixture CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;'])
 sql((T/'fixture-schema.sql').read_text());sql((T/'fixture-baseline.sql').read_text())
 baseline=sql('SELECT * FROM item_template;').stdout
 apply=(T/'migration.sql').read_text();rollback=(T/'rollback.sql').read_text()
 query=json.loads((T/'current-baseline.json').read_text())['query']
 before_rows=sql(query).stdout
 sql(apply)
 after_rows=sql(query).stdout
 (T/'sql-readback.json').write_text(json.dumps({'before':hashlib.sha256(before_rows.encode()).hexdigest(),'after':hashlib.sha256(after_rows.encode()).hexdigest(),'query':query},indent=2))
 a=sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
 sql(apply);assert a==sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
 assert sql('SELECT COUNT(*) FROM item_template WHERE entry BETWEEN 1617000 AND 1617039 AND spellid_1=55884 AND spelltrigger_2=6;').stdout.strip()=='40'
 assert sql('SELECT COUNT(*) FROM coa_client_vanity_collection WHERE BazaarTokenCost=2000;').stdout.strip()=='40'
 sql("UPDATE item_template SET name='owner edit' WHERE entry=1617000;")
 before=sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
 assert sql(rollback,False).returncode and sql(apply,False).returncode
 assert before==sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
 item=json.loads((T/'expected-items.json').read_text())[0]
 for edited in (item['name'].lower(),item['name']+' '):
  sql("UPDATE item_template SET name='"+edited.replace("'","''")+"' WHERE entry=1617000;")
  before=sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
  assert sql(rollback,False).returncode and sql(apply,False).returncode
  assert before==sql('SELECT * FROM item_template ORDER BY entry; SELECT * FROM coa_client_vanity_collection ORDER BY ItemID;').stdout
 sql("UPDATE item_template SET name='"+item['name'].replace("'","''")+"' WHERE entry=1617000;")
 sql(rollback);assert baseline==sql('SELECT * FROM item_template;').stdout
 assert sql('SELECT COUNT(*) FROM coa_client_vanity_collection;').stdout.strip()=='0'
 sql(rollback)
 sql((T/'purchase-fixture-schema.sql').read_text())
 sql("INSERT INTO item_instance(guid,itemEntry,owner_guid,count,enchantments) VALUES(1,975001,7,3000,'');")
 purchase=(T/'transactions/collectible.sql').read_text()
 sql('START TRANSACTION;'+purchase+'COMMIT;')
 assert sql('SELECT count FROM item_instance WHERE guid=1;').stdout.strip()=='1000'
 assert sql('SELECT COUNT(*) FROM account_vanity_collection WHERE account_id=9 AND item_id=1617000;').stdout.strip()=='1'
 assert sql('START TRANSACTION;'+purchase+'COMMIT;',False).returncode
 assert sql('SELECT count FROM item_instance WHERE guid=1;').stdout.strip()=='1000'
 assert sql('SELECT COUNT(*) FROM account_vanity_collection;').stdout.strip()=='1'
 print('PASS actual generated native purchase SQL commits 2000 tokens and one collection item; stale/repeated payment rejects atomically')
 print('PASS disconnected MySQL apply, idempotent retry, 40 teaching items/prices, byte-exact drift rejection before mutation and exact rollback; unrelated item retained')
finally:
 run(['docker','rm','-f',name])
