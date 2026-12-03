from pathlib import Path
import subprocess,os,re
r=Path(__file__).resolve().parents[3];p=Path(__file__).parent
socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(s):return subprocess.check_output(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=s,text=True)
def snapshot():return sql('SELECT spell_id,HEX(ScriptName) FROM spell_script_names ORDER BY spell_id,HEX(ScriptName);SELECT entry,direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus,HEX(comments) FROM spell_bonus_data ORDER BY entry;')
sources=[r/'data/sql/updates/pending_db_world'/x for x in ['rev_20261130_00_area52_steward_redemption.sql','rev_20261130_01_area52_arcane_orb.sql','rev_20261130_90_steward_eternity.sql']]
bindings=[]
for f in sources:bindings.extend((int(i),n) for i,n in re.findall(r"\((\d+), '([^']+)'\)",f.read_text()))
assert len(bindings)==18 and len(set(bindings))==18
expected="Area 52 Steward Align: owner-approved healing power and attack power scaling"
def verify():
 for i,n in bindings:assert sql(f"SELECT COUNT(*) FROM spell_script_names WHERE spell_id={i} AND HEX(ScriptName)=HEX('{n}');").strip()=='1'
 assert sql(f"SELECT COUNT(*) FROM spell_bonus_data WHERE entry=986163 AND ABS(direct_bonus-0.1072)<0.000001 AND dot_bonus=0 AND ABS(ap_bonus-0.048)<0.000001 AND ap_dot_bonus=0 AND HEX(comments)=HEX('{expected}');").strip()=='1'
for existing in [False,True]:
 sql('DROP TABLE IF EXISTS spell_script_names,spell_bonus_data;'+(p/'schema.sql.txt').read_text()+(p/'bonus-schema.sql.txt').read_text())
 sql("INSERT INTO spell_script_names VALUES (20711,'unrelated_spirit'),(123,'preserve_me');INSERT INTO spell_bonus_data VALUES (123,0.4,0.5,0.6,0.7,'keep');")
 if existing:
  for i,n in bindings:sql(f"INSERT INTO spell_script_names VALUES ({i},'{n}');")
  sql("INSERT INTO spell_bonus_data VALUES (986163,0.25,0.3,0.4,0.5,'prior Ω coefficient');")
 before=snapshot();sql('CREATE TEMPORARY TABLE unused (id int);')
 sql('DROP TABLE IF EXISTS backup_bonus;CREATE TABLE backup_bonus LIKE spell_bonus_data;INSERT INTO backup_bonus SELECT * FROM spell_bonus_data WHERE entry=986163;')
 for repeat in range(2):
  for f in sources:sql(f.read_text())
  verify()
 applied=snapshot()
 for drift in ["DELETE FROM spell_script_names WHERE spell_id=986163 AND ScriptName='spell_area52_steward_align_marker';","UPDATE spell_bonus_data SET direct_bonus=0.99 WHERE entry=986163;","UPDATE spell_bonus_data SET comments='changed' WHERE entry=986163;"]:
  sql(drift)
  try:verify()
  except AssertionError:pass
  else:raise AssertionError('Drift incorrectly accepted')
  for f in sources:sql(f.read_text())
  verify();assert snapshot()==applied
 verify()
 if not existing:
  for i,n in bindings:sql(f"DELETE FROM spell_script_names WHERE spell_id={i} AND HEX(ScriptName)=HEX('{n}');")
 sql('DELETE FROM spell_bonus_data WHERE entry=986163;INSERT INTO spell_bonus_data SELECT * FROM backup_bonus;DROP TABLE backup_bonus;')
 assert snapshot()==before
print('PASS exact-schema 18 bindings and Align coefficients: repeated apply, binding/coefficient/comment drift rejected, rollback preserves preexisting and unrelated rows. Offline fixture only.')
