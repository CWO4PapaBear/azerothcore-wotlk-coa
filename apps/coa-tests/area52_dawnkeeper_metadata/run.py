from pathlib import Path
import hashlib,json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE']);out=scope/'metadata-candidate';receipt=json.loads((out/'receipt.json').read_text());queue=json.loads((scope/'queue.json').read_text());records=json.loads((scope/'dependency-records.json').read_text());proposals={r['id']:r for r in json.loads((scope/'agreed-tooltip-proposals.json').read_text())}
status_pattern=re.compile(r'\|c[0-9a-fA-F]{8}(?:NOT VERIFIED|VERIFIED|CERTIFIED)\|r')
def decode(raw):
 magic,n,f,z,ss=struct.unpack_from('<4s4I',raw);assert (magic,f,z)==(b'WDBC',234,936) and len(raw)==20+n*z+ss
 return {r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])},raw[20+n*z:]
def desc(rows,pool,id):
 p=rows[id][170];assert p<len(pool);return pool[p:pool.index(b'\0',p)].decode()
selected={id for row in queue for id in row.get('catalog_ranks',row['all_ranks'])};certified={id for row in queue if row['historical_status']=='CERTIFIED' for id in row.get('catalog_ranks',row['all_ranks'])};pairs={}
numeric={}
for filename in ['dawning-client-gameplay-fields-staged.json','healer-haste-client-fields-staged.json']:
 for p in json.loads((scope/filename).read_text())['proposals']:
  for f in p['fields']:numeric[p['spell'],f['column']]=f
for name,before_path in [('server',scope/'dbc/Spell.dbc'),('client',out/'client-Spell.before.dbc')]:
 before=before_path.read_bytes();after=(out/(name+'-Spell.dbc')).read_bytes();assert hashlib.sha256(before).hexdigest()==receipt['candidates'][name]['before_sha256'];assert hashlib.sha256(after).hexdigest()==receipt['candidates'][name]['after_sha256'];assert not receipt['candidates'][name]['drift']
 rows,pool=decode(before);new,newpool=decode(after);assert rows.keys()==new.keys() and newpool.startswith(pool);changed={}
 for id,r in rows.items():
  cols=[i for i,(a,b) in enumerate(zip(r,new[id])) if a!=b]
  if cols:changed[str(id)]=cols
  assert set(cols)<=({170} if id in selected or id in proposals else set())|{c for sid,c in numeric if sid==id}
  oldtext=desc(rows,pool,id)
  if '|cff00ff00CERTIFIED|r' in oldtext:assert '|cff00ff00CERTIFIED|r' in desc(new,newpool,id)
 assert changed==receipt['candidates'][name]['changed']
 for id in selected:
  text=desc(new,newpool,id);labels=status_pattern.findall(text);assert len(labels)==1 and 'NOT VERIFIED' not in labels[0]
  if id in certified:assert 'CERTIFIED' in labels[0]
 for id,p in proposals.items():
  text=status_pattern.sub('',desc(new,newpool,id));expected=status_pattern.sub('',p['new_description']);normalize=lambda s:re.sub(r'\s+',' ',re.sub(r'@ext:\s*:ext@','',s)).strip();assert normalize(text)==normalize(expected)
  assert text.count('@ext:')==text.count(':ext@')
  for sid,token,index in re.findall(r'\$(\d*)([smhdo])(\d*)',p['new_description'],re.I):
   target=int(sid) if sid else id;assert target in new
   if index:assert 1<=int(index)<=3
 for (id,column),edit in numeric.items():assert new[id][column]==edit['after']
 pairs[name]=new
for id,column in numeric:assert pairs['server'][id][column]==pairs['client'][id][column]
before_status=json.loads((scope/'status.before.json').read_text());after_status=json.loads((out/'status-candidate.json').read_text());before={(x['kind'],x['id']):x for x in before_status['entries']};after={(x['kind'],x['id']):x for x in after_status['entries']};assert len(after)==len(after_status['entries']);keys={(r['kind'],r['id']) for r in queue}
for key,row in before.items():
 if key not in keys or row['status']=='CERTIFIED':assert after[key]==row
for key in keys:assert after[key]['status'] in ['VERIFIED','CERTIFIED']
ids=sorted(row['id'] for row in queue if row['kind']=='mystic');assert len(ids)==9
code=r"""
#define BOOST_BIND_GLOBAL_PLACEHOLDERS
#include "Area52MysticTestAccess.h"
#include <boost/property_tree/json_parser.hpp>
#include <cassert>
#include <set>
int main(int argc,char**argv){assert(argc==2);boost::property_tree::ptree report;boost::property_tree::read_json(argv[1],report);std::set<unsigned>supported{@IDS@};auto access=AscensionMysticEnchant::VerifiedTestAccess(report,[&](unsigned id){return supported.contains(id);});assert(access==supported);for(unsigned account:{1u,100u,99999u}){std::set<unsigned>known{999999};AscensionMysticEnchant::AddVerifiedTestAccess(known,access,{},account);assert(known.size()==10&&known.contains(999999));}auto&entries=report.get_child("entries");for(auto&child:entries)if(child.second.get<std::string>("kind")=="mystic"&&supported.contains(child.second.get<unsigned>("id")))child.second.put("status","Verified");assert(AscensionMysticEnchant::VerifiedTestAccess(report,[&](unsigned id){return supported.contains(id);}).empty());}
""".replace('@IDS@',','.join(map(str,ids)))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t'),str(out/'status-candidate.json')],check=True)
print('PASS paired current-client/server candidate Spell.dbc full-row preservation, exact allowed columns/semantic tooltip changes/tokens, all selected independent labels/Certified preservation,7spell numeric parity and actual serialized native grant reader9Mystics/canonical uppercase/Development no exclusion/permanent ownership controls. Native client UI visual rendering and later current-baseline installation are not executed.')
