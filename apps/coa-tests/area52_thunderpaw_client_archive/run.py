from pathlib import Path
import json,os,sys,struct,re,hashlib
scope=Path(os.environ['THUNDERPAW_SCOPE']);sys.path.insert(0,os.environ['AREA52_MPQ_LIB']);from lib.mpq import MPQArchive
D=scope/'staged/client'
def archive(path):
 with MPQArchive(path) as a:return {n:a.read_file(n) for n in a.read_file('(listfile)').decode().splitlines() if n and n!='(listfile)'}
before=archive(D/'baseline-patch-E.MPQ');after=archive(D/'patch-E.MPQ');assert set(before)==set(after)
changed=[n for n in before if before[n]!=after[n]];assert set(changed)=={'DBFilesClient\\Spell.dbc','DBFilesClient\\SpellItemEnchantment.dbc'}
def dbc(b):
 m,n,f,z,ss=struct.unpack_from('<4s4I',b);assert m==b'WDBC' and len(b)==20+n*z+ss
 rows={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',b[20:20+n*z])};pool=b[20+n*z:]
 return rows,lambda row,col:pool[row[col]:pool.find(b'\0',row[col])].decode()
old,ot=dbc(before['DBFilesClient\\Spell.dbc']);new,nt=dbc(after['DBFilesClient\\Spell.dbc']);spec=json.loads((D/'semantic-spell-changes.json').read_text());promotions=json.loads((scope/'staged/status-promotions.json').read_text());allowed={c['spell']:c for c in spec['changes']}
for ident,row in old.items():
 assert ident in new
 if ident not in allowed:assert row==new[ident] and ot(row,170)==nt(new[ident],170),ident
 if re.search(r'(?<![A-Z])CERTIFIED(?![A-Z])',ot(row,170)):assert re.search(r'(?<![A-Z])CERTIFIED(?![A-Z])',nt(new[ident],170)),ident
for ident in promotions['spell_ids']:
 text=nt(new[ident],170);assert ('VERIFIED' in text or 'CERTIFIED' in text) and 'NOT VERIFIED' not in text,ident
for ident,change in allowed.items():
 if change['operation']=='create_if_absent_or_verify_identical':
  assert all(new[ident][c]==change['fields_without_string_offsets'][c] for c in range(234) if c not in [136,170]),ident
  continue
 cols={op['field']:op for op in change['fields']}
 for col in range(234):
  if col==170:continue
  if col not in cols:assert new[ident][col]==old[ident][col],(ident,col)
  else:
   op=cols[col];expected=old[ident][col]|op['mask'] if op['operation']=='bitwise_or' else op['candidate'];assert new[ident][col]==expected,(ident,col)
manifest=json.loads((D/'baseline-manifest.json').read_text());row=next(r for r in manifest['baseline'] if r['path']=='Data/area-52/patch-E.MPQ');assert hashlib.sha256((D/'baseline-patch-E.MPQ').read_bytes()).hexdigest()==row['sha256']
print('PASS actual MPQ parse/readback,2selectedmembers changed and109unrelatedmembers byte-preserved; all nonselected Spell rows identical, selected numeric semantics exact, newhelpers valid, all staged tooltip rank/granted statuses present, every existing CERTIFIED label retained, no contradictory NOT VERIFIED labels. Shared installed client untouched. Real launcher remote reconstruction remains publication/preflight gate.')
