from pathlib import Path
import json
import os
import re
import subprocess
import time
import uuid

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['STORM_SCOPE'])
realm=os.environ['STORM_REALM']
name='area52-storm-giant-fixture-'+uuid.uuid4().hex[:12]
assert re.fullmatch(r'area52-storm-giant-fixture-[0-9a-f]{12}',name)
def sql(query,database='fixture'):
    result=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-NB','--raw',database],input=query,text=True,capture_output=True)
    if result.returncode:raise RuntimeError('Isolated SQL error '+str(re.findall(r'ERROR ([0-9]+) \(([^)]+)\)',result.stderr)))
    return result.stdout
subprocess.run(['docker','image','inspect','mysql:8.4'],check=True,capture_output=True)
subprocess.run(['docker','run','-d','--name',name,'--label','area52.offline-test=storm-giant','--network','none','--tmpfs','/var/lib/mysql:rw,size=1073741824','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','mysql:8.4'],check=True,capture_output=True)
try:
    for attempt in range(120):
        ready=subprocess.run(['docker','exec',name,'mysqladmin','--protocol=TCP','-h127.0.0.1','-uroot','ping'],capture_output=True)
        if not ready.returncode:break
        time.sleep(.5)
    else:raise RuntimeError('Isolated SQL startup timeout')
    sql('CREATE DATABASE fixture;','mysql')
    sql((scope/('sql-'+realm)/'scripts-schema.sql').read_text())
    baseline=[]
    for line in (scope/('sql-'+realm)/'scripts.tsv').read_text().splitlines():
        spell,script=line.split('\t')
        assert re.fullmatch(r'-?[0-9]+',spell) and re.fullmatch('[A-Za-z0-9_]+',script)
        baseline.append('('+spell+",'"+script+"')")
    baseline.extend(["(-16578,'independent_lower_rank_script')","(453313,'independent_raw_power_script')","(16580,'independent_capstone_script')","(123456,'unrelated_control')"])
    baseline.extend(["(25504,'independent_mainhand_script')","(33750,'independent_offhand_script')"])
    baseline.append("(816164,'independent_focus_script')")
    baseline.append("(2825,'independent_bloodlust_script')")
    sql('INSERT INTO spell_script_names (spell_id,ScriptName) VALUES '+','.join(baseline)+';')
    query='SELECT spell_id,ScriptName FROM spell_script_names ORDER BY spell_id,ScriptName;'
    before=sql(query)
    migration='\n'.join((root/'data/sql/updates/pending_db_world'/name).read_text() for name in ['rev_2026_12_18_00_storm_giant_lightning_mastery.sql','rev_2026_12_18_01_storm_giant_windfury.sql','rev_2026_12_18_02_storm_giant_elemental_focus.sql','rev_2026_12_19_00_storm_giant_bloodlust.sql'])
    sql(migration)
    once=sql(query)
    expected=set(before.splitlines())|{'-16578\taura_area52_lightning_mastery_generation','453313\taura_area52_raw_power','25504\tspell_area52_windfury_damage','33750\tspell_area52_windfury_damage','816164\tspell_sha_elemental_focus','2825\taura_area52_bloodlust_sated'}
    assert set(once.splitlines())==expected and len(once.splitlines())==len(before.splitlines())+6
    assert '16580\taura_wildcard_skillcard_proc' in once.splitlines()
    sql(migration);assert sql(query)==once
    sql((scope/'sql-candidate/rollback-bloodlust.sql').read_text());sql((scope/'sql-candidate/rollback-elemental-focus.sql').read_text());sql((scope/'sql-candidate/rollback-windfury.sql').read_text());sql((scope/'sql-candidate/rollback-bindings.sql').read_text());assert sql(query)==before
    sql(migration);assert sql(query)==once
    result={'status':'PASSED','realm':realm,'schema':'actual captured spell_script_names','baseline_rows':len(before.splitlines()),'candidate_rows':len(once.splitlines()),'repeat_identical':True,'rollback_exact':True,'independent_and_legacy_bindings_preserved':True,'live_mutations':False}
    destination=(scope/'sql-candidate')/(realm+'-fixture-receipt.json');destination.write_text(json.dumps(result,indent=2))
    print('PASS actual realm schema/current binding baseline: add six exact rows in four ordered migrations, repeated apply, exact rollback, reapply, independent rows and legacy max-rank binding preserved. Isolated network-disabled MySQL only; no live SQL executed.')
finally:
    container=json.loads(subprocess.check_output(['docker','inspect',name]))[0]
    assert container['Config']['Labels'].get('area52.offline-test')=='storm-giant'
    subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
