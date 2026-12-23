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
 O=scope/'cloud-package-20261222-r2';tables=json.loads((O/'featured-sql-fixture.json').read_text())['tables']
 for table,row in tables.items():
  schema=row['schema'].split('\t',1)[1].replace('\\n','\n').rstrip()+';'
  sql(schema);insert(table,row['columns'],row['rows'])
 bid=7429962655213657323
 control=dict(zip(tables['area52_build']['columns'],tables['area52_build']['rows'][0]));control['id']=12345678;insert('area52_build',list(control),[list(control.values())])
 before=snapshot(tables);apply=(O/'featured-apply.sql').read_text();rollback=(O/'featured-rollback.sql').read_text()
 queries={table:row['query'] for table,row in tables.items()}
 columns=[c for c in tables['area52_build_revision']['columns'] if c!='created_at']
 queries['area52_build_revision']='SELECT JSON_ARRAY('+','.join('`'+c+'`' for c in columns)+') FROM acore_characters.area52_build_revision WHERE build_id='+str(bid)+' ORDER BY 1;'
 def guarded():return ''.join(sql(q) for q in queries.values())
 beforeguard=guarded();sql(apply);once=snapshot(tables);afterguard=guarded()
 assert sql('SELECT revision FROM area52_build_featured WHERE build_id='+str(bid)+';').strip()=='4'
 assert sql('SELECT revision FROM area52_build_archetype WHERE archetype_id=95;').strip()=='4'
 assert len(once['area52_build_revision'].splitlines())==len(before['area52_build_revision'].splitlines())+1
 assert once['area52_build']==before['area52_build']
 oldrevs=[line for line in once['area52_build_revision'].splitlines() if json.loads(line)[1]!=4]
 assert oldrevs==before['area52_build_revision'].splitlines()
 assert json.loads(sql('SELECT document FROM area52_build_revision WHERE build_id='+str(bid)+' AND revision=4;'))==json.loads((O/'featured-document-after.json').read_text())
 sql(apply);assert snapshot(tables)==once
 sql(rollback);assert snapshot(tables)==before;assert guarded()==beforeguard
 sql(rollback);assert snapshot(tables)==before
 sql(apply);sql('UPDATE area52_build_archetype SET revision=2 WHERE archetype_id=95;');drift=snapshot(tables);assert sql(rollback,expect=False)!=0;assert snapshot(tables)==drift
 sql('UPDATE area52_build_archetype SET revision=4 WHERE archetype_id=95;');sql(rollback);assert snapshot(tables)==before
 sql('INSERT INTO area52_build_revision(build_id,revision,format_version,category,name,document) SELECT build_id,4,format_version,category,name,JSON_OBJECT("wire","foreign") FROM area52_build_revision WHERE build_id='+str(bid)+' AND revision=3;');foreign=snapshot(tables);assert sql(apply,expect=False)!=0;assert snapshot(tables)==foreign
 sql('DELETE FROM area52_build_revision WHERE build_id='+str(bid)+' AND revision=4;');sql(apply);assert guarded()==afterguard
 sql(rollback);assert snapshot(tables)==before
 (O/'featured-verification-query.sql').write_text('\n'.join(queries.values()))
 (O/'featured-before-rows.txt').write_text(beforeguard);(O/'featured-after-rows.txt').write_text(afterguard)
 receipt={'status':'PASSED','apply_sha256':hashlib.sha256(apply.encode()).hexdigest(),'rollback_sha256':hashlib.sha256(rollback.encode()).hexdigest(),'current_captured_schemas':True,'insert_revision4_only':True,'original_revisions_and_owner_and_unrelated_build_preserved':True,'featured_and_archetype_cas_atomic':True,'repeat_identical':True,'exact_rollback':True,'refuses_pointer_drift':True,'refuses_foreign_revision4':True,'before_sha256':hashlib.sha256(beforeguard.encode()).hexdigest(),'after_sha256':hashlib.sha256(afterguard.encode()).hexdigest(),'network':'none','live_mutations':False}
 (O/'featured-sql-receipt.json').write_text(json.dumps(receipt,indent=2));print('PASS isolated actualMySQL Featured revision4/CAS/repeat/rollback/drift/foreignrevision guards; originalowner/revisions/unrelatedbuild preserved.')
finally:
 container=json.loads(subprocess.check_output(['docker','inspect',name]))[0];assert container['Config']['Labels'].get('area52.offline-test')=='shadowseer';subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
