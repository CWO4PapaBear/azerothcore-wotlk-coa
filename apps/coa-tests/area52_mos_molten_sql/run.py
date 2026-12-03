from pathlib import Path
import subprocess,json,os
r=Path(__file__).resolve().parents[3]
socket=os.environ['MOS_FIXTURE_SOCKET']
def sql(query):
 p=subprocess.run(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=query,capture_output=True,text=True);assert p.returncode==0,'isolatedSQLfailure';return p.stdout.splitlines()
migration=(r/'data/sql/updates/pending_db_world/zzzzzzzz_area52_mos_molten_core_dispel.sql').read_text()
for prior in [False,True]:
 sql('DROP TABLE IF EXISTS spell_script_names,backup_binding;'+json.loads(Path(__file__).with_name('schema.json').read_text())['ddl'])
 sql("INSERT INTO spell_script_names VALUES(-172,'existing_handler'),(999,'unrelated');")
 if prior:sql("INSERT INTO spell_script_names VALUES(-172,'spell_area52_molten_core_dispel');")
 before=sql('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName;')
 sql("CREATE TABLE backup_binding LIKE spell_script_names;INSERT INTO backup_binding SELECT * FROM spell_script_names WHERE spell_id=-172 AND HEX(ScriptName)=HEX('spell_area52_molten_core_dispel');")
 for repeat in range(2):
  sql(migration);assert sql("SELECT COUNT(*) FROM spell_script_names WHERE spell_id=-172 AND HEX(ScriptName)=HEX('spell_area52_molten_core_dispel');")==['1']
 sql("DELETE FROM spell_script_names WHERE spell_id=-172 AND HEX(ScriptName)=HEX('spell_area52_molten_core_dispel');INSERT INTO spell_script_names SELECT * FROM backup_binding;")
 assert sql('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName;')==before
 print('PASS exact deployed schema negative Corruption-rank binding apply/reapply and scoped backup rollback preserving unrelated handlers; prior owned binding='+str(prior))
