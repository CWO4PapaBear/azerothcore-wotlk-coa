import json
from pathlib import Path
import subprocess,os
r=Path(__file__).resolve().parents[3];p=Path(__file__).parent;socket=os.environ['MOS_ABILITIES_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
tables=['spell_script_names','spell_bonus_data'];scopes=["(spell_id IN (954553,954555,954556,954557,954558,954559,954560) AND HEX(ScriptName)=HEX('spell_area52_dispatch')) OR (spell_id IN (760050,760412,760413,760414,760415,760416) AND HEX(ScriptName)=HEX('spell_area52_gloomblade')) OR (spell_id=760187 AND HEX(ScriptName)=HEX('aura_area52_gloomblade')) OR (spell_id=954501 AND HEX(ScriptName)=HEX('spell_area52_smoke_bomb_defense'))",'entry IN (760193,760425,760426,760427,760428,760429)']
source=(r/'data/sql/updates/pending_db_world/rev_20261202000080_area52_mos_abilities.sql').read_text()
def snapshot():return sql('SELECT spell_id,HEX(ScriptName) FROM spell_script_names ORDER BY spell_id,HEX(ScriptName);SELECT entry,direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus,HEX(comments) FROM spell_bonus_data ORDER BY entry;')
def verify():
 assert sql('SELECT COUNT(*) FROM spell_script_names WHERE '+scopes[0]+';').strip()=='15'
 assert sql("SELECT COUNT(*) FROM spell_bonus_data WHERE "+scopes[1]+" AND ABS(direct_bonus-0.0779)<0.000001 AND dot_bonus=0 AND ABS(ap_bonus-0.0779)<0.000001 AND ap_dot_bonus=0 AND HEX(comments)=HEX('Area52 Gloomblade');").strip()=='6'
for prior in [False,True]:
 sql('DROP TABLE IF EXISTS '+','.join(tables)+';'+''.join(json.loads((p/'schemas.json').read_text())[t] for t in tables))
 sql("INSERT INTO spell_script_names VALUES (760050,'unrelated_handler'),(999,'keep');INSERT INTO spell_bonus_data VALUES (999,0.4,0.5,0.6,0.7,'keep Ω');")
 if prior:sql("INSERT INTO spell_script_names VALUES (760050,'spell_area52_gloomblade');INSERT INTO spell_bonus_data VALUES (760193,0.4,0.5,0.6,0.7,'prior Ω');")
 before=snapshot()
 for table,scope in zip(tables,scopes):sql(f'DROP TABLE IF EXISTS backup_{table};CREATE TABLE backup_{table} LIKE {table};INSERT INTO backup_{table} SELECT * FROM {table} WHERE {scope};')
 for repeat in range(2):sql(source);verify()
 applied=snapshot()
 for drift in ["DELETE FROM spell_script_names WHERE spell_id=760050 AND ScriptName='spell_area52_gloomblade';","UPDATE spell_bonus_data SET ap_bonus=0 WHERE entry=760193;"]:
  sql(drift)
  try:verify()
  except AssertionError:pass
  else:raise AssertionError('drift accepted')
  sql(source);verify();assert snapshot()==applied
 for table,scope in zip(tables,scopes):sql(f'DELETE FROM {table} WHERE {scope};INSERT INTO {table} SELECT * FROM backup_{table};')
 assert snapshot()==before
 prefix=''
 for statement in source.split(';'):
  if not statement.strip():continue
  prefix+=statement+';';sql(prefix)
  for table,scope in zip(tables,scopes):sql(f'DELETE FROM {table} WHERE {scope};INSERT INTO {table} SELECT * FROM backup_{table};')
  assert snapshot()==before
 print('PASS exact-schema15bindings/6coefficients apply/reapply, drift rejection, scoped backup restore and each-statement interruption rollback; prior rows='+str(prior))
