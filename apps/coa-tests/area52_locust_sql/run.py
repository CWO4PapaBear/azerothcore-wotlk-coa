from pathlib import Path
import os,subprocess,json
here=Path(__file__).parent
root=here.parents[2]
socket=os.environ['STEWARD_FIXTURE_SOCKET']
def sql(text,check=True):
    p=subprocess.run(['mysql','-uroot','--socket='+socket,'-BN','--raw','fixture'],input=text,text=True,capture_output=True)
    if check and p.returncode:raise RuntimeError(p.stderr)
    return p
def rows():
    return sql('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName;SELECT * FROM spell_ranks ORDER BY first_spell_id,`rank`;').stdout
sql(''.join(json.loads((here/'schema.json').read_text())))
sql("INSERT INTO spell_script_names VALUES(979114,'preserved_control'),(1234,'unrelated_control');INSERT INTO spell_ranks VALUES(1234,1234,1),(1234,1235,2);")
before=rows()
migration=(root/'data/sql/updates/pending_db_world/rev_20261203_locust_enchants.sql').read_text()
sql('START TRANSACTION;'+migration+'COMMIT;')
after=rows()
assert sql("SELECT COUNT(*) FROM spell_script_names WHERE ScriptName IN ('spell_area52_poison_bomb','aura_area52_poison_bomb','aura_area52_cobra_venom','spell_area52_locust_swarm','spell_area52_toxic_surge');").stdout.strip()=='6'
assert sql('SELECT COUNT(*) FROM spell_ranks WHERE first_spell_id=954052;').stdout.strip()=='8'
assert '979114\tpreserved_control' in after and '1234\tunrelated_control' in after
sql('START TRANSACTION;'+migration+'COMMIT;');assert rows()==after
rollback=(here/'rollback.sql.txt').read_text()
assert sql((here/'preflight.sql.txt').read_text()).stdout.strip()=='1'
sql('INSERT INTO spell_ranks VALUES(954052,954499,9);')
changed=rows();rejected=sql(rollback,False)
assert rejected.returncode and rows()==changed
sql('DELETE FROM spell_ranks WHERE spell_id=954499;')
sql("INSERT INTO spell_script_names VALUES(979115,'aura_area52_poison_bomb');")
changed=rows();rejected=sql(rollback,False)
assert rejected.returncode and rows()==changed
sql("DELETE FROM spell_script_names WHERE spell_id=979115 AND ScriptName='aura_area52_poison_bomb';")
sql(rollback);assert rows()==before
failed=sql('START TRANSACTION;'+migration+"INSERT INTO spell_ranks VALUES(1234,1234,1);COMMIT;",False)
assert failed.returncode and '1062' in failed.stderr and rows()==before
print('PASS exact Cloud InnoDB utf8mb4 schemas, scoped binding/rank migration apply, idempotency, rollback, preserved unrelated rows and injected transaction failure; no live data changes.')
