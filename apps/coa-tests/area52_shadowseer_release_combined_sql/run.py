from pathlib import Path
import json,os,re,subprocess,time,uuid,hashlib
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE']);name='area52-shadowseer-fixture-'+uuid.uuid4().hex[:12]
assert re.fullmatch(r'area52-shadowseer-fixture-[0-9a-f]{12}',name)
def sql(query,database='acore_characters',expect=True):
 r=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-NB','--raw',database],input=query,text=True,capture_output=True)
 if expect and r.returncode:raise RuntimeError('Isolated fixture SQL failed '+str(re.findall(r'ERROR ([0-9]+) (([^)]+))',r.stderr)))
 return r.stdout if expect else r.returncode
def literal(v):
 if v is None:return 'NULL'
 if isinstance(v,(dict,list)):v=json.dumps(v,separators=(',',':'))
 if isinstance(v,str):return "'"+v.replace('\\','\\\\').replace("'","''")+"'"
 return str(v)
def insert(table,cols,rows):
 if rows:sql('INSERT INTO `'+table+'` ('+','.join('`'+c+'`' for c in cols)+') VALUES '+','.join('('+','.join(map(literal,row))+')' for row in rows)+';')
def snapshot(tables):return {table:sql('SELECT JSON_ARRAY('+','.join('`'+c+'`' for c in row['columns'])+') FROM `'+table+'` ORDER BY 1;') for table,row in tables.items()}
subprocess.run(['docker','image','inspect','mysql:8.4'],check=True,capture_output=True)
subprocess.run(['docker','run','-d','--name',name,'--label','area52.offline-test=shadowseer','--network','none','--tmpfs','/var/lib/mysql:rw,size=1073741824','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','mysql:8.4'],check=True,capture_output=True)


try:
 for attempt in range(120):
  if subprocess.run(['docker','exec',name,'mysqladmin','--protocol=TCP','-h127.0.0.1','-uroot','ping'],capture_output=True).returncode==0:break
  time.sleep(.5)
 else:raise RuntimeError('Isolated fixture startup timed out')
 sql('CREATE DATABASE acore_characters; CREATE DATABASE acore_world;','mysql')
 O=scope/'cloud-package-20261222-r2';W=scope.parent;P=W/'package/area52-shadowseer-cloud-20261222-r2'
 char=json.loads((O/'featured-sql-fixture.json').read_text())['tables'];v=json.loads((scope/'void-world-fixture.json').read_text());a=json.loads((scope/'additional-world-fixture.json').read_text());world={**{k:v[k] for k in ['creature_template','creature_template_model']},**{k:a[k] for k in ['spell_proc','spell_script_names']}}
 for database,tables in [('acore_characters',char),('acore_world',world)]:
  for table,row in tables.items():
   schema=row['schema'].split('\t',1)[1].replace('\\n','\n').rstrip()+';';assert 'ENGINE=InnoDB' in schema
   sql('USE '+database+';'+schema)
   if row['rows']:
    sql('INSERT INTO '+database+'.`'+table+'` ('+','.join('`'+c+'`' for c in row['columns'])+') VALUES '+','.join('('+','.join(map(literal,r))+')' for r in row['rows'])+';')
 def full():return {database+'.'+table:sql('SELECT JSON_ARRAY('+','.join('`'+c+'`' for c in row['columns'])+') FROM '+database+'.`'+table+'` ORDER BY 1;') for database,tables in [('acore_characters',char),('acore_world',world)] for table,row in tables.items()}
 query=(O/'release-verification-query.sql').read_text();guard=lambda:sql(query,'acore_world')
 before=full();beforeguard=guard();apply=(P/'server/apply.sql').read_text();undo=(P/'server/rollback.sql').read_text()
 sql(apply,'acore_world');once=full();afterguard=guard();assert before!=once
 sql(apply,'acore_world');assert full()==once and guard()==afterguard
 import importlib.util
 file=W/'client-source/tools/deployment/cloud_activation.py';spec=importlib.util.spec_from_file_location('shadowseer_actual_stable_sql_runner',file);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.sql=lambda q:sql(q,'acore_world').encode()
 package={'verification_query':query,'before_rows_sha256':hashlib.sha256(beforeguard.encode()).hexdigest(),'after_rows_sha256':hashlib.sha256(afterguard.encode()).hexdigest(),'rollback_rows_sha256':hashlib.sha256(beforeguard.encode()).hexdigest(),'rollback':'rollback.sql'}
 assert module.readback(package)==package['after_rows_sha256'];module.restore_rows(package,P/'server');assert full()==before and module.readback(package)==package['before_rows_sha256'];module.restore_rows(package,P/'server');assert full()==before
 broken=apply.replace('INSERT INTO `acore_world`.`creature_template`','INSERT INTO `acore_world`.`missing_fixture_table`',1);assert broken!=apply;assert sql(broken,'acore_world',expect=False)!=0;assert full()==before
 sql('UPDATE acore_characters.area52_build_archetype SET revision=2 WHERE archetype_id=95;');drift=full();assert sql(apply,'acore_world',expect=False)!=0;assert full()==drift
 sql('UPDATE acore_characters.area52_build_archetype SET revision=3 WHERE archetype_id=95;');sql(apply,'acore_world');assert guard()==afterguard;module.restore_rows(package,P/'server');assert full()==before
 (O/'release-before-rows.txt').write_text(beforeguard);(O/'release-after-rows.txt').write_text(afterguard)
 receipt={'status':'PASSED','all8tables_actual_schemas_innodb':True,'combined_apply_sha256':hashlib.sha256(apply.encode()).hexdigest(),'combined_rollback_sha256':hashlib.sha256(undo.encode()).hexdigest(),'native_stable_runner_readback_and_restore_rows':True,'repeat_identical':True,'rollback_exact_all8tables':True,'failed_midworld_dml_rolls_back_both_databases':True,'featured_pointer_drift_leaves_all_world_rows_unchanged':True,'before_rows_sha256':package['before_rows_sha256'],'after_rows_sha256':package['after_rows_sha256'],'network':'none','live_mutations':False}
 (O/'combined-sql-receipt.json').write_text(json.dumps(receipt,indent=2));print('PASS actual stable readback/restore on combined8table MySQL transaction: exact apply/repeat/rollback and atomic failure/drift protection. No live writes.')
finally:
 container=json.loads(subprocess.check_output(['docker','inspect',name]))[0];assert container['Config']['Labels'].get('area52.offline-test')=='shadowseer';subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
