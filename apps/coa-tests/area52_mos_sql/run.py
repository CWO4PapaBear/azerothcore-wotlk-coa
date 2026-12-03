from pathlib import Path
import subprocess,os,json
r=Path(__file__).resolve().parents[3];p=Path(__file__).parent;socket=os.environ['MOS_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
tables=['spell_script_names','spell_proc','spell_bonus_data'];scopes=["spell_id IN (81182,979750,980046) AND HEX(ScriptName)=HEX('aura_area52_master_shadows')","SpellId IN (81182,979750,980046)",'entry=980050']
source=(r/'data/sql/updates/pending_db_world/rev_20261202_master_shadows.sql').read_text()
def snapshot():return sql('SELECT spell_id,HEX(ScriptName) FROM spell_script_names ORDER BY spell_id,HEX(ScriptName);SELECT * FROM spell_proc ORDER BY SpellId;SELECT entry,direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus,HEX(comments) FROM spell_bonus_data ORDER BY entry;')
def verify():
 assert sql("SELECT COUNT(*) FROM spell_script_names WHERE spell_id IN (81182,979750,980046) AND HEX(ScriptName)=HEX('aura_area52_master_shadows');").strip()=='3'
 expected=['81182\t16\t1\t2\t0\t0\t0\t100\t0\t0','979750\t16\t1\t2\t0\t0\t0\t50\t5000\t0','980046\t327696\t1\t2\t0\t0\t2\t100\t0\t0']
 assert sql('SELECT SpellId,ProcFlags,SpellTypeMask,SpellPhaseMask,HitMask,AttributesMask,DisableEffectsMask,Chance,Cooldown,Charges FROM spell_proc WHERE SpellId IN (81182,979750,980046) ORDER BY SpellId;').strip().splitlines()==expected
 assert sql("SELECT COUNT(*) FROM spell_bonus_data WHERE entry=980050 AND ABS(direct_bonus-0.115)<0.000001 AND dot_bonus=0 AND ABS(ap_bonus-0.115)<0.000001 AND ap_dot_bonus=0 AND HEX(comments)=HEX('Master of Shadows - Dark Intent');").strip()=='1'
for prior in [False,True]:
 sql('DROP TABLE IF EXISTS '+','.join(tables)+';'+''.join(json.loads((p/'schemas.json').read_text())[t] for t in tables))
 sql("INSERT INTO spell_script_names VALUES (980046,'unrelated_handler'),(999,'keep');INSERT INTO spell_bonus_data VALUES (999,0.4,0.5,0.6,0.7,'keep Ω');INSERT INTO spell_proc (SpellId,Chance) VALUES (999,73);")
 if prior:sql("INSERT INTO spell_script_names VALUES (980046,'aura_area52_master_shadows');INSERT INTO spell_bonus_data VALUES (980050,0.4,0.5,0.6,0.7,'prior Ω');INSERT INTO spell_proc (SpellId,Chance) VALUES (81182,83);")
 before=snapshot()
 for table,scope in zip(tables,scopes):sql(f'DROP TABLE IF EXISTS backup_{table};CREATE TABLE backup_{table} LIKE {table};INSERT INTO backup_{table} SELECT * FROM {table} WHERE {scope};')
 for repeat in range(2):sql(source);verify()
 applied=snapshot()
 for drift in ["DELETE FROM spell_script_names WHERE spell_id=980046 AND ScriptName='aura_area52_master_shadows';","UPDATE spell_proc SET Cooldown=0 WHERE SpellId=979750;","UPDATE spell_bonus_data SET ap_bonus=0 WHERE entry=980050;"]:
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
  prefix+=statement+';'
  sql(prefix)
  for table,scope in zip(tables,scopes):sql(f'DELETE FROM {table} WHERE {scope};INSERT INTO {table} SELECT * FROM backup_{table};')
  assert snapshot()==before
 print('PASS exact-schema migration apply/reapply, binding/proc/coefficient drift rejection, scoped backup restoration and each-statement interruption rollback; prior rows='+str(prior))
