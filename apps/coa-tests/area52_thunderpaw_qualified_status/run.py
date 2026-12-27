from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def read(path):
 b=path.read_bytes();m,n,f,z,ss=struct.unpack_from('<4s4I',b);assert m==b'WDBC' and len(b)==20+n*z+ss
 rows={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',b[20:20+n*z])};pool=b[20+n*z:]
 return rows,lambda row,col:pool[row[col]:pool.find(b'\0',row[col])].decode()
before,oldtext=read(scope/'dbc/Spell.dbc');after,newtext=read(scope/'staged/server/Spell.dbc');spec=json.loads((scope/'staged/client/pre-status-semantic-spell-changes.json').read_text())
expected={ident:list(row) for ident,row in before.items()}
for change in spec['changes']:
 ident=change['spell']
 if change['operation']=='create_if_absent_or_verify_identical':expected[ident]=change['fields_without_string_offsets'];continue
 for op in change['fields']:
  col=op['field']
  if op['type']=='string':continue
  expected[ident][col]=op['reference_after'] if op['operation']=='bitwise_or' else op['candidate']
assert set(expected)==set(after)
for ident,row in after.items():assert all(row[col]==expected[ident][col] for col in range(234) if col not in [136,170]),ident
status=json.loads((scope/'staged/server/verified-access.json').read_text());old=json.loads((scope/'status.cloud.before.json').read_text());lookup={(r['kind'],r['id']):r for r in status['entries']}
for r in old['entries']:
 if r['status']=='CERTIFIED':assert lookup[(r['kind'],r['id'])]==r
promotions=json.loads((scope/'staged/status-promotions.json').read_text())
for ident in promotions['spell_ids']:assert 'VERIFIED' in newtext(after[ident],170) or 'CERTIFIED' in newtext(after[ident],170)
selected=[r['root'] for r in json.loads((scope/'queue.json').read_text()) if r['kind']=='mystic'];assert len(selected)==9
for ident in selected:assert lookup[('mystic',ident)]['status'] in ['VERIFIED','CERTIFIED']
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SELECTED@',','.join(str(i)+'u' for i in selected))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-DBOOST_BIND_GLOBAL_PLACEHOLDERS','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check'),str(scope/'staged/server/verified-access.json')],check=True)
print('PASS staged status-only invariance: all non-string mechanics identical to qualified semantic candidate; selected rank/granted footer coverage and existing tester CERTIFIED records preserved; actual native VerifiedTestAccess JSON reader admits9supportedselected MEs with uppercase statuses, excludes unsupported/titlecase and duplicate/schema errors, account exclusion preserves permanent ownership. Actual Cloud account-id/config preflight remains a release gate.')
