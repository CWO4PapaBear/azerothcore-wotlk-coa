from pathlib import Path
import json,os,re,subprocess,time,uuid,hashlib
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE']);name='area52-shadowseer-fixture-'+uuid.uuid4().hex[:12]
assert re.fullmatch(r'area52-shadowseer-fixture-[0-9a-f]{12}',name)
def sql(query,database='fixture',expect=True):
 r=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-NB','--raw',database],input=query,text=True,capture_output=True)
 if expect and r.returncode:raise RuntimeError('Isolated fixture SQL failed '+str(re.findall(r'ERROR ([0-9]+) (([^)]+))',r.stderr)))
 return r.stdout if expect else r.returncode
def literal(v):
 if v is None:return 'NULL'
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
 sql('CREATE DATABASE fixture;','mysql')
 v=json.loads((scope/'void-world-fixture.json').read_text());a=json.loads((scope/'additional-world-fixture.json').read_text());tables={**{k:v[k] for k in ['creature_template','creature_template_model']},**{k:a[k] for k in ['spell_proc','spell_script_names']}}
 for table,row in tables.items():
  schema=row['schema'].split('\t',1)[1].replace('\\n','\n').rstrip()+';'
  sql(schema)
  insert(table,row['columns'],row['rows'])
 insert('spell_script_names',['spell_id','ScriptName'],[[92560,'independent_same_spell_script'],[123456,'unrelated_control']])
 before=snapshot(tables)
 files=sorted((ROOT/'data/sql/updates/pending_db_world').glob('rev_2026_12_20_*_shadowseer_*.sql'));assert len(files)==5
 migrations='\n'.join(p.read_text() for p in files)
 O=scope/'cloud-package-20261222-r2';guard=json.loads((O/'baseline/sql-guard.json').read_text())
 queries=[q.replace(' ORDER BY 1;'," AND ScriptName<>'independent_same_spell_script' ORDER BY 1;") if table=='spell_script_names' else q for table,q in guard['queries'].items()]
 beforeguard=''.join(sql(q) for q in queries);assert beforeguard==(O/'baseline/sql.before.txt').read_text()
 sql(migrations);once=snapshot(tables);afterguard=''.join(sql(q) for q in queries)
 (O/'world-before-rows.txt').write_text(beforeguard);(O/'world-after-rows.txt').write_text(afterguard)

 assert len(once['creature_template'].splitlines())==len(before['creature_template'].splitlines())+1
 assert len(once['creature_template_model'].splitlines())==len(before['creature_template_model'].splitlines())+1
 assert len(once['spell_proc'].splitlines())==len(before['spell_proc'].splitlines())+2
 assert len(once['spell_script_names'].splitlines())==len(before['spell_script_names'].splitlines())+4
 row=json.loads(sql('SELECT JSON_ARRAY(SpellId,SchoolMask,SpellFamilyName,SpellFamilyMask0,SpellFamilyMask1,SpellFamilyMask2,ProcFlags,SpellTypeMask,SpellPhaseMask,HitMask,AttributesMask,DisableEffectsMask,ProcsPerMinute,Chance,Cooldown,Charges) FROM spell_proc WHERE SpellId=965738;'))
 assert row==[965738,0,6,8192,0,0,65536,1,1,0,0,3,0,100,0,1]
 assert sql('SELECT ScriptName,AIName FROM creature_template WHERE entry=80624;').strip()=='npc_ascension_summoned_effect'
 assert sql('SELECT CreatureDisplayID FROM creature_template_model WHERE CreatureID=80624;').strip()=='15882'
 sql(migrations);assert snapshot(tables)==once
 new=json.loads((scope/'void-candidate-rows.json').read_text());rollback=[]
 for table in ['creature_template_model','creature_template']:
  for row in new[table]['rows']:
   rollback.append('DELETE FROM `'+table+'` WHERE '+' AND '.join('`'+c+'` <=> '+literal(value) for c,value in zip(new[table]['columns'],row))+';')
 rollback.append("DELETE FROM spell_script_names WHERE spell_id=92560 AND ScriptName='spell_ascension_summoned_effect_summon';")
 rollback.append("DELETE FROM spell_script_names WHERE spell_id=-15259 AND ScriptName='aura_area52_darkness';")
 cols=tables['spell_proc']['columns'];assert len(cols)==len(row if False else [965738,0,6,8192,0,0,65536,1,1,0,0,3,0,100,0,1])
 rollback.append('DELETE FROM spell_proc WHERE '+' AND '.join('`'+c+'` <=> '+literal(value) for c,value in zip(cols,[965738,0,6,8192,0,0,65536,1,1,0,0,3,0,100,0,1]))+';')
 rollback.append('DELETE FROM spell_proc WHERE '+' AND '.join('`'+c+'` <=> '+literal(value) for c,value in zip(cols,[-15259,0,6,8421376,524288,64,327680,1,2,0,2,5,0,0,0,0]))+';')
 rollback.append("DELETE FROM spell_script_names WHERE spell_id=-30283 AND ScriptName='spell_area52_fury_void';")
 rollback.append("DELETE FROM spell_script_names WHERE spell_id=-47258 AND ScriptName='aura_area52_backdraft';")
 rollback='\n'.join(rollback);sql(rollback);assert snapshot(tables)==before
 sql(migrations);assert snapshot(tables)==once
 assert sql('SELECT definitely_missing_column FROM spell_proc;',expect=False)!=0
 sql(rollback);assert snapshot(tables)==before
 sql(migrations);assert snapshot(tables)==once
 dest=O/'world-sql-candidate';dest.mkdir(exist_ok=True);(dest/'rollback-shadowseer.sql').write_text(rollback+'\n');(dest/'fixture-receipt.json').write_text(json.dumps({'status':'PASSED','migrations':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'repeat_identical':True,'exact_guarded_rollback':True,'failure_then_explicit_restore':True,'control_rows_preserved':True,'live_mutations':False,'limits':'Network-disabled temporary MySQL using actual captured schemas; SQL transport and deployment wrapper not exercised. No activation package implied.'},indent=2))
 print('PASS five actual Shadowseer migrations against captured schemas: exact row changes, repeat apply, guarded exact rollback, explicit restore after SQL failure, reapply, independent same-spell binding preserved. No live writes.')
finally:
 container=json.loads(subprocess.check_output(['docker','inspect',name]))[0];assert container['Config']['Labels'].get('area52.offline-test')=='shadowseer';subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
