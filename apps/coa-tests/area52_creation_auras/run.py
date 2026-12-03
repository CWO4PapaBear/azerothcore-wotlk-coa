from pathlib import Path
import json,os,sys,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
T=Path(os.environ['AREA52_AURA_FIXTURE'])
sys.path.insert(0,str(R/'tools/vanity_auras'))
from generate import DBC,generate
sys.path.insert(0,str(R/'tools/featured_catalog'))
import catalog_worker as worker
import catalog_rewards as rewards
from catalog_auras import AURAS
catalog=json.loads((R/'tools/vanity_auras/catalog.json').read_text())
inputs={p.stem:p.read_bytes() for p in (T/'integrated-input').glob('*.dbc')}
result=generate(inputs,catalog)
tables={n:DBC(b) for n,b in result.items()}
originals={n:DBC(b) for n,b in inputs.items()}
for name,before in inputs.items():
 original=originals[name];after=tables[name]
 assert after.pool[:len(original.pool)]==original.pool
 assert after.rows[:len(original.rows)]==original.rows,(name,'unrelated records changed')
 assert result[name]==(T/'integrated-client'/(name+'.dbc')).read_bytes(),name
def rejected(fn):
 try:fn()
 except (ValueError,KeyError):return
 raise AssertionError('Invalid input accepted')
rejected(lambda:generate(result,catalog))
bad=dict(inputs);bad['Spell']=inputs['Spell'][:-1];rejected(lambda:generate(bad,catalog))
for e in catalog['auras']:
 s=tables['Spell'].index[e['spell']]
 assert s[71:74]==[6,0,0] and s[95:98]==[4,0,0]
 assert s[40]==21 and s[28]==1 and s[86:89]==[1,0,0]
 assert not any(s[111:114]) and not any(s[209:213])
 assert s[131:133]==[e['visual'],0]
 original=originals['Spell'].index[364020]
 allowed={0,131,132,133,*range(136,152),*range(153,169),*range(170,186),*range(187,203)}
 assert all(a==b for i,(a,b) in enumerate(zip(s,original)) if i not in allowed)
 v=tables['SpellVisual'].index[e['visual']];assert v[4]==e['kit'] and not any(v[1:4]) and not any(v[5:10])
 k=tables['SpellVisualKit'].index[e['kit']];assert k[1:3]==[0xFFFFFFFF]*2 and k[15:17]==[0,0]
 old=originals['SpellVisualKit'].index[e['source_kit']];assert k[3:15]==old[3:15]
 oldattach=[r[2:] for r in originals['SpellVisualKitModelAttach'].rows if r[1]==e['source_kit']]
 newattach=[r[2:] for r in tables['SpellVisualKitModelAttach'].rows if r[1]==e['kit']]
 assert oldattach==newattach
 v=tables['VanityCollection'].index[e['vanity_row']]
 assert v[1]==e['item'] and v[76]==e['spell'] and v[2]==2151677954 and v[4:7]==[0,0,2000]
 assert AURAS[e['item']]==e['spell']
server={n:DBC((T/'server'/(n+'.dbc')).read_bytes()) for n in ('Spell','Item','VanityCollection')}
for e in catalog['auras']:
 for name,key in [('Spell','spell'),('Item','item'),('VanityCollection','vanity_row')]:
  assert server[name].index[e[key]][0]==e[key]
 assert server['Spell'].index[e['spell']][71:74]==[6,0,0]
details=(T/'reference/server/CharacterCreationArchetypeDetails.dbc').read_bytes()
archetype=141
record={'revision':1,'summary':None,'items':None,'effects':None,'incarnations':None,'weapons':None}
baseline=DBC(details)
for e in catalog['auras']:
 record['aura']=[e['item']]
 output,_=worker.render(details,{archetype:record},[],inputs['Item'])
 for original,row in zip(baseline.rows,DBC(output).rows):
  if row[1]==archetype:
   assert row[11]==e['spell'] and row[:11]==original[:11] and row[12:]==original[12:]
  else:assert row==original
record['aura']=[0];output,_=worker.render(details,{archetype:record},[],inputs['Item']);assert all(r[11]==0 for r in DBC(output).rows if r[1]==archetype)
record['aura']=[999];rejected(lambda:worker.render(details,{archetype:record},[],inputs['Item']))
for text in ['1:999','2:1617000','1:-1','1:1617000junk','1:1617000\n###AREA52_FEATURED_AURA\n1:1617001']:
 rejected(lambda:worker.records('141\t1\t00',lambda _: {'Category':8,'Description':'###AREA52_ARCHETYPE_ID\n141\n###AREA52_FEATURED_AURA\n'+text}))
def table(rows,fields,size=None):
 size=size or fields*4
 return struct.pack('<4s4I',b'WDBC',len(rows),fields,size,1)+b''.join(struct.pack('<'+str(len(r))+'I',*r) for r in rows)+b'\0'
setrow=[90141]+[0]*52;bundle=[0]*77;bundle[0:2]=[1,9901141];bundle[18:20]=[558679,123]
sets=table([setrow],53);vanity=table([bundle],76,308);appearances=table([],17)
for e in catalog['auras']:
 record['aura']=[e['item']]
 _,out,_=rewards.render(sets,vanity,appearances,{141:record},{},{})
 members=DBC(out).rows[0][18:42];assert e['item'] in members and 558679 not in members and 123 in members
record['aura']=[0];_,out,_=rewards.render(sets,vanity,appearances,{141:record},{},{})
assert 558679 not in DBC(out).rows[0][18:42]
print('PASS 40 cosmetic-only aura records, native layouts, all original data preserved, duplicate/collision rejection, server copies, worker selection/clear/invalid and reward bundles')
