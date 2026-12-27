from pathlib import Path
import hashlib,json,os,re,struct,sys
scope=Path(os.environ['STORM_SCOPE']);realm=os.environ['STORM_REALM'];W=scope.parent
sys.path[:0]=[str(W/'featured-cloud-save-review-20261119/runtime/mpq'),str(W/'launcher-cloud-release-20261118'),str(W/'launcher-cloud-release-20261118/tools')]
from lib.mpq import MPQArchive
from launcher import fullclient
def sha(data):return hashlib.sha256(data).hexdigest()
staging=scope/'staging'/realm;receipt=json.loads((staging/'receipt.json').read_text());assert sha((staging/'patch-E.MPQ').read_bytes())==receipt['archive_after_sha256']
with MPQArchive(staging/'patch-E.MPQ') as a:
 actual={n for n in a.read_file('(listfile)').decode().splitlines() if n and n.lower() not in ['(listfile)','(attributes)','(signature)']};assert actual==set(receipt['all_members_after'])
 for name,digest in receipt['all_members_after'].items():assert sha(a.read_file(name))==digest
 for name,digest in receipt['all_members_before'].items():
  if name not in receipt['changed_members']:assert receipt['all_members_after'][name]==digest
queue=json.loads((scope/'queue.json').read_text());ids={id for r in queue for id in r.get('all_ranks',[r['root']])};assert len(ids)==276;proposals=json.loads((scope/'tooltip-text-proposals.json').read_text())
def table(data):
 magic,n,f,z,ss=struct.unpack_from('<4s4I',data);assert (magic,f,z)==(b'WDBC',234,936) and len(data)==20+n*z+ss
 return {r[0]:r for r in struct.iter_unpack('<234I',data[20:20+n*z])},data[20+n*z:]
for file in ['Spell.server.dbc','Spell.client.dbc']:
 rows,pool=table((staging/file).read_bytes())
 for id in ids:
  text=pool[rows[id][170]:].split(b'\0',1)[0].decode();labels=re.findall(r'\|c[0-9a-fA-F]{8}(?:NOT VERIFIED|VERIFIED|CERTIFIED)\|r',text);assert len(labels)==1 and labels[0] in ['|cffffff00VERIFIED|r','|cff00ff00CERTIFIED|r'],(file,id,labels)
 for field in proposals['numeric_fields']:assert rows[field['spell']][field['field']]==field['after_bits']
 for id in [16255,16302,16303,16304,16305,816305]:
  text=pool[rows[id][170]:].split(b'\0',1)[0].decode();assert '40%' in text and 'periodic damage ticks' in text
 for id in [100,6178,11578]:
  text=pool[rows[id][170]:].split(b'\0',1)[0].decode();assert '8 second cooldown' in text and 'remaining Charge can still be used' in text and '16 second' in text
 for id in [63370,63372,863372]:assert b'donds' not in pool[rows[id][170]:].split(b'\0',1)[0]
after=json.loads((staging/'verified-access.json').read_text());before=json.loads((scope/'package-baselines'/realm/'status.before.json').read_text());assert sum(a!=b for a,b in zip(before['entries'],after['entries']))==14 and all(a==b for a,b in zip(before['entries'],after['entries']) if a['status']=='CERTIFIED')
access=json.loads((staging/'access-reader-receipt.json').read_text());assert access['status']=='PASSED' and access['ledger_sha256']==sha((staging/'verified-access.json').read_bytes())
result={'state':'PASSED','realm':realm,'rank_labels_checked':276,'status_promotions':14,'certified_preserved':True,'unrelated_archive_members_preserved':receipt['preserved_members'],'owned_tooltip_and_numeric_fields_checked':True,'native_access_reader':'PASSED','shared_client_unchanged':False,'publication':False}
if realm=='cloud':
 old=json.loads((scope/'published-baseline/manifest.json').read_text());manifest=fullclient.validate(json.loads((scope/'publication/release/manifest.json').read_text()),'CWO4PapaBear/Area52-FreePick-Client');assert len(old['components'])==len(manifest['components']) and sum(a!=b for a,b in zip(old['components'],manifest['components']))==1
 assert manifest['server_build']==json.loads((scope/'source.json').read_text())['cloud']['candidate_runtime_sha256']
 component=next(c for c in manifest['components'] if any(f['path'].casefold()=='data/area-52/patch-e.mpq' for f in c['files']))
 def fetch(url,target,limit,report):
  data=(scope/'publication/release'/url.rsplit('/',1)[1]).read_bytes();assert len(data)<=limit;target.write_bytes(data)
 output=Path('/results')/'launcher-verification';output.mkdir(exist_ok=True);assembled=output/'assembled.MPQ';fullclient.stage(component,assembled,output/'cache',fetch,lambda _:None);assert sha(assembled.read_bytes())==receipt['archive_after_sha256']
 assert json.loads((scope/'publication/release/area52.json').read_text())['manifest_sha256']==sha((scope/'publication/release/manifest.json').read_bytes());assert json.loads((scope/'catalog-replay-inputs.json').read_text())['candidate_preserves_current_cloud_catalog'];result['real_launcher_assembly']='PASSED';result['catalog_replay']='PASSED'
shared=Path('/mnt/d/DML WOTLK Client Side/Ascension A52 Free Pick/ascension-live/ascension-live/Data/area-52/patch-E.MPQ')
if shared.exists():assert sha(shared.read_bytes())==proposals['client_archive_sha256'];result['shared_client_unchanged']=True
(Path('/results')/'staging'/realm/'final-data-qualification.json').write_text(json.dumps(result,indent=2))
print('PASS final '+realm+' package data:276single canonical rank labels,14ledger changes, everyCERTIFIED preserved, all unrelated archive members unchanged, owned fields match. Cloud real launcher assembles exact candidate and current catalog replay preserved; no install/publication.')
