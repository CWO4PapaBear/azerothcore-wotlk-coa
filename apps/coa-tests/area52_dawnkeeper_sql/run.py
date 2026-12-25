from pathlib import Path
import os,re,subprocess
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE']);socket=os.environ['DAWNKEEPER_SQL_SOCKET']
def sql(text):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=text,text=True)
source=root/'data/sql/updates/pending_db_world/rev_2026_12_23_00_dawnkeeper_procs.sql';update=source.read_text()+(root/'data/sql/updates/pending_db_world/rev_2026_12_24_00_dawnkeeper_light_of_dawn.sql').read_text();bindings=[(-760106,'spell_area52_light_of_dawn'),(979202,'aura_area52_glimmer_of_light'),(53563,'spell_pal_beacon_of_light'),(20216,'spell_dummysystem_healing_divine_favor_spent')]
owned=' OR '.join("(spell_id="+str(id)+" AND HEX(ScriptName)=HEX('"+name+"'))" for id,name in bindings)
def snapshot():return sql('SELECT * FROM spell_proc ORDER BY SpellId;SELECT spell_id,HEX(ScriptName) FROM spell_script_names ORDER BY spell_id,HEX(ScriptName);')
def verify():
 for id,flags in [(979202,17408)]:
  row=sql('SELECT * FROM spell_proc WHERE SpellId='+str(id)+';').strip().split('\t');assert list(map(float,row))==[id,0,0,0,0,0,flags,2,2,0,0,0,0,100,0,0]
 for line in (scope/'sql/proc.tsv').read_text().splitlines():
  values=line.split('\t')
  if int(values[0]) in [81520,53651]:assert sql('SELECT * FROM spell_proc WHERE SpellId='+values[0]+';').strip().split('\t')==values
 for id,name in bindings:assert sql("SELECT COUNT(*) FROM spell_script_names WHERE spell_id="+str(id)+" AND HEX(ScriptName)=HEX('"+name+"');").strip()=='1'
for existing in [False,True]:
 sql('DROP TABLE IF EXISTS spell_proc,spell_script_names,backup_proc,backup_scripts;'+(scope/'sql/spell_proc-schema.sql.txt').read_text()+(scope/'sql/spell_script_names-schema.sql.txt').read_text())
 for line in (scope/'sql/proc.tsv').read_text().splitlines():
  values=line.split('\t');assert len(values)==16 and all(re.fullmatch(r'-?\d+(\.\d+)?',v) for v in values);sql('INSERT INTO spell_proc VALUES ('+','.join(values)+');')
 for line in (scope/'sql/scripts.tsv').read_text().splitlines():
  id,name=line.split('\t');assert re.fullmatch(r'-?\d+',id) and re.fullmatch(r'[a-zA-Z0-9_]+',name);sql("INSERT INTO spell_script_names VALUES ("+id+",'"+name+"');")
 sql("INSERT INTO spell_script_names VALUES (979202,'unrelated_binding');INSERT INTO spell_proc (SpellId,Chance) VALUES (999999,73);")
 if existing:
  for id,name in bindings:sql("INSERT IGNORE INTO spell_script_names VALUES ("+str(id)+",'"+name+"');")
 before=snapshot();sql('CREATE TABLE backup_proc LIKE spell_proc;INSERT INTO backup_proc SELECT * FROM spell_proc WHERE SpellId IN(979202,81520,53651);CREATE TABLE backup_scripts LIKE spell_script_names;INSERT INTO backup_scripts SELECT * FROM spell_script_names WHERE '+owned+';')
 sql(update);verify();applied=snapshot();sql(update);verify();assert snapshot()==applied
 for drift in ['UPDATE spell_proc SET Chance=0 WHERE SpellId=979202;',"DELETE FROM spell_script_names WHERE spell_id=979202 AND ScriptName='aura_area52_glimmer_of_light';"]:
  sql(drift)
  try:verify()
  except AssertionError:pass
  else:raise AssertionError('Drift was accepted')
  sql(update);verify();assert snapshot()==applied
 sql('DELETE FROM spell_proc WHERE SpellId IN(979202,81520,53651);INSERT INTO spell_proc SELECT * FROM backup_proc;DELETE FROM spell_script_names WHERE '+owned+';INSERT INTO spell_script_names SELECT * FROM backup_scripts;');assert snapshot()==before
print('PASS exact current MySQL schemas and captured rows: Dawnkeeper migration applies twice, one proc full-row value and4bindings, detects chance/binding drift; exact scoped rollback restores absent/preexisting cases and retains unrelated rows and same-spell foreignbindings. Offline database only; updater ledger/package activation not invoked.')

group_update=(root/'data/sql/updates/pending_db_world/rev_2026_12_23_01_dawnkeeper_growing_nonstack.sql').read_text()
for existing in [False,True]:
 sql('DROP TABLE IF EXISTS spell_group,spell_group_stack_rules,backup_group;'+(scope/'sql/spell_group-schema.sql.txt').read_text()+(scope/'sql/spell_group_stack_rules-schema.sql.txt').read_text())
 for filename,table,columns in [('all_groups.tsv','spell_group','id,spell_id'),('group_rules.tsv','spell_group_stack_rules','group_id,stack_rule')]:
  tuples=[]
  for line in (scope/'sql'/filename).read_text().splitlines():
   values=line.split('\t');assert len(values)==2 and all(re.fullmatch(r'-?\d+',v) for v in values);tuples.append('('+','.join(values)+')')
  sql('INSERT INTO '+table+' ('+columns+') VALUES '+','.join(tuples)+';')
 assert sql('SELECT stack_rule FROM spell_group_stack_rules WHERE group_id=1095;').strip()=='4'
 if existing:sql('INSERT IGNORE INTO spell_group VALUES(1095,977990);')
 def group_snapshot():return sql('SELECT * FROM spell_group ORDER BY id,spell_id;SELECT * FROM spell_group_stack_rules ORDER BY group_id;')
 before=group_snapshot();sql('CREATE TABLE backup_group LIKE spell_group;INSERT INTO backup_group SELECT * FROM spell_group WHERE id=1095 AND spell_id=977990;')
 sql(group_update);applied=group_snapshot();assert sql('SELECT COUNT(*) FROM spell_group WHERE id=1095 AND spell_id=977990;').strip()=='1';sql(group_update);assert group_snapshot()==applied
 sql('DELETE FROM spell_group WHERE id=1095 AND spell_id=977990;');assert group_snapshot()!=applied;sql(group_update);assert group_snapshot()==applied
 sql('DELETE FROM spell_group WHERE id=1095 AND spell_id=977990;INSERT INTO spell_group SELECT * FROM backup_group;');assert group_snapshot()==before
print('PASS exact-schema Growing Light group1095 membership migration, original Inspiration/AncestralFortitude and rule4 preserved, apply/repeat/drift/scoped rollback for absent/preexisting cases. Offline SQL only.')
