from pathlib import Path
import os,json,struct,hashlib
T=Path(os.environ['SHADOWSEER_SCOPE']);B=T/'cloud-package-20261222/baseline'
b=(B/'Spell.before.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);assert f==234 and z==936;rows={r[0]:r for r in struct.iter_unpack('<234I',b[20:20+n*z])};records=json.loads((T/'dependency-records.json').read_text());columns=[*range(136),*range(204,234)];diff=[]
for id,v in records.items():
 if int(id) not in rows:diff.append({'id':int(id),'missing':True});continue
 for c in columns:
  if rows[int(id)][c]!=v['fields'][c]:diff.append({'id':int(id),'column':c,'cloud':rows[int(id)][c],'reviewed':v['fields'][c]})
dev=json.loads((T/'effective-sql.json').read_text());cloud=json.loads((T/'cloud-effective-sql-current.json').read_text());sql={}
for key in ['conditions','spell_area','scripts','proc','linked','bonus','threat','pet_auras','groups','stack_rules']:
 sql[key]=sorted(dev[key].splitlines())==sorted(cloud[key].splitlines())
out={'records':len(records),'cloud_server_dbc_sha256':hashlib.sha256(b).hexdigest(),'numeric_columns_checked':len(columns),'numeric_differences':diff,'scoped_sql_equal':sql,'overrides_empty_both':not dev['override_rows'] and not cloud['override_rows'],'live_mutations':False,'limits':'Frozen read-only raw baselines; all runtime custom corrections and future release numeric patches are separate. Localized string offsets intentionally excluded; tooltip reconciliation handled by client release stage.'}
(T/'cloud-source-reconciliation/data-identity.json').write_text(json.dumps(out,indent=2));assert not diff,diff[:20];assert all(sql.values()) and out['overrides_empty_both'];print('PASS all'+str(len(records))+' reviewedrawspell numericfields matchactualCloudreleasebaseline; all10scopedSQLsets equalDevelopment; bothSQLoverride tables empty; runtimecorrection order qualifiedseparately. No livewrites.')
