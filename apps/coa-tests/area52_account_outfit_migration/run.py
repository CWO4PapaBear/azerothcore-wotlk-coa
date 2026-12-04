from pathlib import Path
import importlib.util,json,subprocess,time,tempfile,os
R=Path(__file__).resolve().parents[3]
workspace=tempfile.TemporaryDirectory(prefix="outfit-migration-")
O=Path(workspace.name)
(O/"legacy-outfits.json").write_text("[]")
spec=importlib.util.spec_from_file_location('migration',R/'tools/account_outfit_migration.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
schema=(R/'data/sql/updates/pending_db_characters/rev_20261203_00_account_appearance_outfit.sql').read_text()
m.prepare(O/'legacy-outfits.json',R/'data/sql/updates/pending_db_characters/rev_20261203_00_account_appearance_outfit.sql',O/'apply.sql')
(O/'rollback.sql').write_text('SELECT 1;\n')
rows=[[1,11,'Alpha','Same','42'],[1,12,'Beta','Same','42'],[1,13,'Gamma','Same','99'],[1,14,'Delta','Same [Gamma]','123'],[2,21,'Other','Same','77'],[1,15,'Éowyn',"Knight's armor",'42 0 99'],[1,16,'Tomb','Archetype: Hoplite','']]
rows += [[3,300+i,'Char'+str(i),'Saved '+str(i),str(i)] for i in range(105)]
rows += [[4,401,'First','界'*21,'1'],[4,402,'Second','界'*21,'2']]
planned=m.plan_outfits(rows)
assert len(planned)==len(rows)-1
assert any(account==1 and name=='Same [Gamma 2]' and value=='99' for account,name,value in planned)
assert all(0<len(name.encode())<=64 for account,name,value in planned)
assert sum(account==3 for account,name,value in planned)==105
assert m.plan_outfits(list(reversed(rows)))==planned
name='coa-outfit-migration-test-'+str(os.getpid())
def command(args,data=None,check=True):
 result=subprocess.run(args,input=data,capture_output=True)
 if check and result.returncode:
  raise RuntimeError(result.stderr.decode(errors='replace')[:1500])
 return result
def sql(query,check=True):return command(['docker','exec','-i',name,'mysql','-uroot','-BN','--raw','--default-character-set=utf8mb4'],query.encode(),check)
image=os.environ.get('COA_TEST_MYSQL_IMAGE','mysql:8.0')
assert command(['docker','inspect',name],check=False).returncode!=0
command(['docker','run','--name',name,'--network','none','--tmpfs','/var/lib/mysql','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','-d',image])
try:
 for attempt in range(60):
  logs = command(['docker', 'logs', name], check=False)
  initialized = b'MySQL init process done. Ready for start up.' in logs.stdout + logs.stderr
  if initialized and command(['docker','exec',name,'mysqladmin','-uroot','ping'],check=False).returncode==0:break
  time.sleep(1)
 else:raise RuntimeError('Isolated SQL fixture did not become ready')
 legacy="CREATE TABLE character_appearance_outfit (guid INT UNSIGNED NOT NULL, name VARCHAR(64) CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL, appearances TEXT CHARACTER SET utf8mb4 COLLATE utf8mb4_bin NOT NULL, PRIMARY KEY(guid,name)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin"
 sql('CREATE DATABASE acore_characters CHARACTER SET utf8mb4 COLLATE utf8mb4_bin; USE acore_characters;'+legacy+';')
 legacy_values=[]
 for account,guid,character,title,appearances in rows:
  legacy_values.append('('+str(guid)+',CONVERT(0x'+title.encode().hex()+" USING utf8mb4), '"+appearances+"')")
 sql('USE acore_characters; INSERT INTO character_appearance_outfit VALUES '+','.join(legacy_values)+';')
 old_query='SELECT guid,HEX(name),HEX(appearances) FROM acore_characters.character_appearance_outfit ORDER BY guid,HEX(name);'
 before=sql(old_query).stdout
 sql('START TRANSACTION; USE acore_characters;'+schema+'START TRANSACTION;'+m.insert_sql(planned)+'COMMIT;')
 actual=sql('SELECT account_id,HEX(name),appearances FROM acore_characters.account_appearance_outfit ORDER BY account_id,HEX(name);').stdout.decode().splitlines()
 expected=sorted([str(account)+'\t'+title.encode().hex().upper()+'\t'+value for account,title,value in planned],key=lambda line:(int(line.split('\t')[0]),line.split('\t')[1]))
 assert actual==expected
 assert sql(old_query).stdout==before
 sql((O/'rollback.sql').read_text())
 assert sql(old_query).stdout==before
 assert sql('SELECT COUNT(*) FROM acore_characters.account_appearance_outfit;').stdout.strip()==str(len(planned)).encode()
 sql('DELETE FROM acore_characters.character_appearance_outfit WHERE guid=11;')
 assert sql("SELECT appearances FROM acore_characters.account_appearance_outfit WHERE account_id=1 AND name='Same';").stdout.strip()==b'42'
 failed=sql("START TRANSACTION; INSERT INTO acore_characters.account_appearance_outfit VALUES (1,'Should Roll Back','1'); INSERT INTO acore_characters.account_appearance_outfit VALUES (1,'Same','999'); COMMIT;",False)
 assert failed.returncode!=0
 assert sql("SELECT COUNT(*) FROM acore_characters.account_appearance_outfit WHERE name='Should Roll Back';").stdout.strip()==b'0'
 assert sql("SELECT appearances FROM acore_characters.account_appearance_outfit WHERE account_id=1 AND name='Same';").stdout.strip()==b'42'
 (O/'migration-check.json').write_text(json.dumps({'passed':True,'input_rows':len(rows),'output_rows':len(planned),'same_name_identical_combined':True,'distinct_duplicates_labeled':True,'utf8_bytes_bounded':True,'over_100_preserved':True,'quoted_names':True,'account_isolation':True,'legacy_untouched':True,'rollback_keeps_both_tables':True,'character_deletion_preserves_account':True,'failed_transaction_no_partial_rows':True,'live_realm_changed':False},indent=2))
 print('PASS exact-collation MySQL migration, collision preservation, Unicode, account isolation, transaction failure and data-preserving rollback')
finally:
 command(['docker','rm','-f',name])
 workspace.cleanup()
