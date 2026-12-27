from pathlib import Path
import os,json,subprocess,hashlib
scope=Path(os.environ['THUNDERPAW_SCOPE']);baseline=json.loads((scope/'release-baseline.json').read_text());D=scope/'staged/server';name='area52-thunderpaw-offline-sql-20261226'
def sql(text):
 r=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-BN','--raw','--default-character-set=utf8mb4'],input=text.encode(),capture_output=True,timeout=60)
 assert r.returncode==0,r.stderr.decode()[-1200:]
 return r.stdout
assert subprocess.check_output(['docker','inspect','--format','{{.HostConfig.NetworkMode}}',name],text=True).strip()=='none'
ddl='SET FOREIGN_KEY_CHECKS=0; DROP DATABASE IF EXISTS acore_characters; DROP DATABASE IF EXISTS acore_world; CREATE DATABASE acore_world; CREATE DATABASE acore_characters; USE acore_world;'
for table,text in baseline['schemas'].items():
 schema=text.split('\t',1)[1].strip()
 ddl+=('USE acore_characters;' if '.' in table else 'USE acore_world;')+schema+';'
row=json.loads(baseline['rows'].splitlines()[0]);document=json.dumps(row[2],separators=(',',':')).encode().hex()
ddl+="INSERT INTO acore_characters.area52_build_revision(build_id,revision,category,name,document) VALUES(7217908919226811811,3,8,'Thunderpaw',CONVERT(0x"+document+" USING utf8mb4));"
legacy=json.loads((scope/'empowered-stormstrike.cloud-before.json').read_text())['procs'][0].split('\t');assert len(legacy)==16
ddl+='USE acore_world; INSERT INTO spell_proc VALUES('+','.join(legacy)+');'
ddl+="INSERT INTO spell_script_names VALUES(965985,'unrelated_control'); INSERT INTO spell_bonus_data VALUES(42,0.5,0,0,0,'control');"
sql(ddl)
query='USE acore_world;'+(D/'verification-query.sql').read_text();before=sql(query);assert before==baseline['rows'].encode(),(before[:100],baseline['rows'][:100])
controls="USE acore_world; SELECT * FROM spell_proc WHERE SpellId=-30798; SELECT * FROM spell_script_names WHERE ScriptName='unrelated_control'; SELECT * FROM spell_bonus_data WHERE entry=42;"
saved=sql(controls);apply='USE acore_world;'+(D/'apply.sql').read_text();rollback='USE acore_world;'+(D/'rollback.sql').read_text()
sql(apply);after=sql(query);assert after!=before;assert sql(controls)==saved
sql(apply);assert sql(query)==after and sql(controls)==saved
sql(rollback);assert sql(query)==before and sql(controls)==saved
sql(rollback);assert sql(query)==before and sql(controls)==saved
sql(apply);assert sql(query)==after
hashes={k:hashlib.sha256(v).hexdigest() for k,v in [('before_rows_sha256',before),('after_rows_sha256',after),('rollback_rows_sha256',before)]}
(D/'sql-verification.json').write_text(json.dumps({'state':'PASSED_ISOLATED_MYSQL','hashes':hashes,'rows_before':len(before.splitlines()),'rows_after':len(after.splitlines()),'schema_source':'release-baseline.json SHOW CREATE TABLE','network':'none','idempotent_apply_and_rollback':True,'unrelated_rows_and_legacy_proc_preserved':True},indent=2))
print('PASS actual MySQL ordered4migrations+guardedoverview edit, exact Cloud baseline readback, repeated apply/rollback, full return to baseline, unrelated rows and legacy proc preserved. Disposable network-isolated database only; no live SQL performed.')
