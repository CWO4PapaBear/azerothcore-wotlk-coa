from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
snapshot=json.loads((scope/'current-cloud-refresh-4/cloud-snapshot.json').read_text());row=next(r for r in snapshot['builds'] if r[0]=='7217908919226811811' and r[1]==3);wire=bytes.fromhex(row[4]['wire'])
before=json.loads((scope/'build.decoded.json').read_text());after=json.loads((scope/'staged/build.candidate.json').read_text())
assert all(before[k]==after[k] for k in before if k!='Description')
summary=json.loads((scope/'creation-reference.json').read_text())['rows'][0]['strings']['53'];assert after['Description'].startswith('### OVERVIEW\n'+summary+'\n\n### ROTATION')
assert wire.count(before['Description'].encode()+b'\0')==1
expected=wire.replace(before['Description'].encode()+b'\0',after['Description'].encode()+b'\0')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@WIRE@',','.join(map(str,wire))).replace('@EXPECTED@',','.join(map(str,expected))).replace('@DESCRIPTION@',json.dumps(after['Description'],ensure_ascii=False)).replace('@NAME@',json.dumps(before['Name']))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native Featured protocol Decode/Encode round-trip of current Cloud rev3; exact creation summary and corrected above3rotation string only, every other wire field and assignment byte preserved. No stored build revision or live metadata changed.')
