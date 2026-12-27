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
    baseline.append("(123456,'unrelated_control')")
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

    import contextlib,hashlib,importlib.util,tempfile,types,shutil
    from unittest.mock import patch
    runner=scope.parent/'client-source/tools/deployment'/(realm+'_activation.py')
    spec=importlib.util.spec_from_file_location('isolated_storm_runner',runner);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    package_index=json.loads((scope/'packages.json').read_text());real_manifest=Path(package_index[realm]['server_manifest']);real_package=json.loads(real_manifest.read_text());real_root=real_manifest.parent
    assert hashlib.sha256((real_root/real_package['binary']).read_bytes()).hexdigest()==json.loads((scope/'source.json').read_text())[realm]['candidate_runtime_sha256']
    rollback='\n'.join((scope/'sql-candidate'/p).read_text() for p in ['rollback-bloodlust.sql','rollback-elemental-focus.sql','rollback-windfury.sql','rollback-bindings.sql'])
    read_query='SELECT JSON_ARRAY(`spell_id`,`ScriptName`) FROM spell_script_names WHERE spell_id IN (-16578,453313,25504,33750,816164,2825) ORDER BY `spell_id`,`ScriptName`;'
    sql(rollback);assert sql(query)==before
    controls_before=sql(query)
    def digest_bytes(value):return hashlib.sha256(value).hexdigest()
    expected_before=digest_bytes(sql(read_query).encode());sql(migration);expected_after=digest_bytes(sql(read_query).encode());sql(rollback)
    cases=[]
    with tempfile.TemporaryDirectory(prefix='storm-runner-sql-') as temporary:
        home=Path(temporary);private=home/'private';private.mkdir();status=private/'status.json';status_before=(scope/'package-baselines'/realm/'status.before.json').read_bytes();status_after=(real_root/real_package['status']).read_bytes();status.write_bytes(status_before)
        calls=[]
        def fake_command(args,*unused,**options):
            calls.append(args)
            assert args[0] in ['docker','fixture-create']
            return b''
        def fixture_preflight(package,payload):
            module.validate(package,payload)
            assert module.readback(package)==package['before_rows_sha256']
            return {'fixture':True,'HostConfig':{'RestartPolicy':{'Name':'no'}}}
        def fail_ready(*unused,**options):raise RuntimeError('Intentional isolated readiness failure')
        with contextlib.ExitStack() as stack:
            for key,value in {'ROOT':private,'STATUS':status,'sql':lambda text:sql(text).encode(),'command':fake_command,'inspect':lambda name:{'Id':'fixture-'+name},'preflight':fixture_preflight,'create_args':lambda *a,**k:['fixture-create'],'check_server_dbcs':lambda *a:None,'client_closed':lambda *a:None,'ready':lambda *a,**k:None,'subprocess':types.SimpleNamespace(run=lambda *a,**k:types.SimpleNamespace(returncode=0))}.items():stack.enter_context(patch.object(module,key,value))
            if realm=='cloud':stack.enter_context(patch.object(module,'shutdown_notice',lambda *a:None))
            else:stack.enter_context(patch.object(module,'report_development_players',lambda:0))
            for case in ['success','repeat-apply','rollback-after-complete-sql','rollback-interrupted-sql']:
                if case not in ['repeat-apply']:sql(rollback);status.write_bytes(status_before)
                payload=home/case;shutil.copytree(real_root,payload)
                package=json.loads(json.dumps(real_package));package['id']='area52-storm-exact-fixture-'+case
                package['before_rows_sha256']=expected_after if case=='repeat-apply' else expected_before;assert package['after_rows_sha256']==expected_after;assert package['rollback_rows_sha256']==expected_before
                if case=='rollback-interrupted-sql':
                    file=payload/package['apply'];file.write_text(migration.split(';',1)[0]+';\nINTENTIONALLY_INVALID_SQL;\n')
                    next(row for row in package['artifacts'] if row['path']==package['apply'])['sha256']=module.digest(file)
                clientroot=home/'client';clientroot.mkdir(exist_ok=True);module.CLIENT=clientroot
                for item in package.get('client_replacements',[]):
                    original=Path(item['target']);assert module.digest(original)==item['before_sha256']
                    destination=clientroot/original.name;shutil.copy2(original,destination);item['target']=str(destination)
                status.write_bytes(status_before)
                manifest=payload/'package.json';manifest.write_text(json.dumps(package))
                failed=False
                with patch.object(module,'ready',fail_ready if case=='rollback-after-complete-sql' else lambda *a,**k:None):
                    try:module.run(manifest,False)
                    except RuntimeError:
                        if not case.startswith('rollback'):raise
                        failed=True
                state=json.loads((private/'deployments'/package['id']/'state.json').read_text())
                if case.startswith('rollback'):
                    assert failed and state['status']=='rolled_back';assert sql(query)==controls_before;assert status.read_bytes()==status_before
                else:
                    assert not failed and state['status']=='complete';assert sql(query)==once;assert status.read_bytes()==status_after
                cases.append({'case':case,'state':state['status'],'all_rows_exact':True,'status_exact':True})
            assert calls and all(command[0] in ['docker','fixture-create'] for command in calls)
        sql(rollback);assert sql(query)==before
    (scope/'sql-candidate'/(realm+'-exact-package-roundtrip.json')).write_text(json.dumps({'status':'PASSED','exact_package_manifest_sha256':hashlib.sha256(real_manifest.read_bytes()).hexdigest(),'runner':str(runner),'runner_sha256':hashlib.sha256(runner.read_bytes()).hexdigest(),'cases':cases,'transport_limits':'Actual run/validate/readback/apply/rollback/status/transaction journaling execute. SQL is transported only to disposable network-disabled MySQL. Docker world lifecycle, preflight environment, readiness and Cloud notice are explicit adapters; no actual gameplay process/realm/client/remote/feed access. Fresh exact-package CheckOnly remains required.'},indent=2))
    print('PASS EXACT PACKAGE '+realm+' actual activation runner: six bindings/four migrations, successful/repeated apply, exact SQL/status rollback after applied SQL and deliberately interrupted SQL, unrelated controls preserved; only isolated MySQL touched.')

    result={'status':'PASSED','realm':realm,'schema':'actual captured spell_script_names','baseline_rows':len(before.splitlines()),'candidate_rows':len(once.splitlines()),'repeat_identical':True,'rollback_exact':True,'independent_and_legacy_bindings_preserved':True,'live_mutations':False}
    destination=(scope/'sql-candidate')/(realm+'-fixture-receipt.json');destination.write_text(json.dumps(result,indent=2))
    print('PASS actual realm schema/current binding baseline: add six exact rows in four ordered migrations, repeated apply, exact rollback, reapply, independent rows and legacy max-rank binding preserved. Isolated network-disabled MySQL only; no live SQL executed.')
finally:
    container=json.loads(subprocess.check_output(['docker','inspect',name]))[0]
    assert container['Config']['Labels'].get('area52.offline-test')=='storm-giant'
    subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
