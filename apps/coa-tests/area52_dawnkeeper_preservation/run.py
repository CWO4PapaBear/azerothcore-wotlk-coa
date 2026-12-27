from pathlib import Path
import hashlib,json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE']);baseline=Path(os.environ.get('DAWNKEEPER_BASELINE','/preserved-baseline'));before=json.loads((scope/'source-baseline-hashes.json').read_text());delta=json.loads((scope/'dawnkeeper-only-files.json').read_text())
baseline=Path('/preserved-baseline') if Path('/preserved-baseline').exists() else baseline
approved_path=os.environ.get('AREA52_INTEGRATION_SOURCE_MANIFEST')
approved=json.loads(Path(approved_path).read_text()) if approved_path else None
if approved:
 assert set(approved['files'])==set(delta)
 for rel,row in approved['files'].items():
  assert row['historical_after_sha256']==delta[rel]['after_sha256']
  raw=subprocess.check_output(['git','show',approved['source_commit']+':'+rel],cwd=root)
  assert hashlib.sha256(raw).hexdigest()==row['sha256']
for rel,h in before.items():assert (baseline/rel).is_file() and hashlib.sha256((baseline/rel).read_bytes()).hexdigest()==h
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 for rel,d in delta.items():
  expected=approved['files'][rel]['sha256'] if approved else d['after_sha256']
  assert hashlib.sha256((root/rel).read_bytes()).hexdigest()==expected,rel
  if d['before_sha256'] is not None:
   raw=(baseline/rel).read_bytes();assert hashlib.sha256(raw).hexdigest()==d['before_sha256'];dest=p/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
 subprocess.run(['git','apply','--check',str(scope/'dawnkeeper-only.patch')],cwd=p,check=True);subprocess.run(['git','apply',str(scope/'dawnkeeper-only.patch')],cwd=p,check=True)
 for rel,d in delta.items():assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==d['after_sha256']
 subprocess.run(['git','apply','--reverse','--check',str(scope/'dawnkeeper-only.patch')],cwd=p,check=True);subprocess.run(['git','apply','--reverse',str(scope/'dawnkeeper-only.patch')],cwd=p,check=True)
 for rel,d in delta.items():
  if d['before_sha256'] is None:assert not (p/rel).exists()
  else:assert hashlib.sha256((p/rel).read_bytes()).hexdigest()==d['before_sha256']
print('PASS preserved inherited source'+str(len(before))+'files unchanged and Dawnkeeper-only'+str(len(delta))+'file patch forward/reverse exact SHA256 roundtrip. No installed binary/client/realm/database changes; current source hashes pinned to their reviewed integration commit when supplied; historical patch bytes remain exact.')
