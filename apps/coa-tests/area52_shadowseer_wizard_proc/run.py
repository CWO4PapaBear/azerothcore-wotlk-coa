from pathlib import Path
import json,os,struct,subprocess,tempfile,collections
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
inc=(root/'src/server/coa/Area52Worldforged.inc').read_text();native=(root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());original=json.loads((scope/'wizard-original-contract.json').read_text());assert original['sha256']=='5fe1b0052e53fa3652e6cf3c524c654035078652f2eefda7d5b377800a32ed54';old=original['records'];assert old['781505']['name']==old['781504']['name']+' SLS' and old['781505']['chance']==50 and old['781505']['triggers'][:2]==[781300,781301];assert records['781505']['fields'][35]==50
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<4i',raw[20:20+n*z])};assert durations[records['781300']['fields'][40]]==12000 and durations[records['780999']['fields'][40]]==20000
setup=[]
for id,r in records.items():setup.append('manager.spells['+id+']={'+id+',{{'+str(r['fields'][116])+'},{'+str(r['fields'][117])+'},{'+str(r['fields'][118])+'}}};')
chains=collections.defaultdict(list)
for first,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text()):
 if str(id) in records:chains[first].append((rank,id))
for first,chain in chains.items():
 chain=sorted(chain)
 for i,(_,id) in enumerate(chain):setup.append('manager.roots['+str(id)+']='+str(first)+';'+('manager.next['+str(id)+']='+str(chain[i+1][1])+';' if i+1<len(chain) else ''))
bolts=next(r['all_ranks'] for r in json.loads((scope/'queue.json').read_text()) if r['key']=='ability:2712')
functions='\n'.join(block(inc,key) for key in ['bool WorldforgedTriggerMatches(', 'bool WorldforgedMatches(', 'int32 WorldforgedAmount(', 'void ProcWorldforged('])+ '\n'+block(native,'void Area52Worldforged::Damage(').replace('Area52Worldforged::Damage','Damage')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTIONS@',functions).replace('@POWERS@',block((root/'src/server/shared/SharedDefines.h').read_text(),'enum Powers')+';').replace('@SETUP@',''.join(setup)).replace('@BOLTS@',','.join(str(id)+'u' for id in bolts))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS WizardShadowBolt original SLS78150550% and current native catalog, allSBnative ranks/authorizedreplacement/recursive-cycle bound; whole damage dispatcher/candidate selection/ProcWorldforged/amount functions at levels1..80,copies1..3, chance independent of copies, failure and duplicateevents,20sshared marker, CD-cast failure, base-mana4/8/12% and resource-cap call transport, owner/realm/dead/null/self/pet/zero/wrongsource exclusions. Native custom amount roundtrip separate; actor/mana storage and replacement-origin services adapted, persistence/readiness/metadata separate.')
