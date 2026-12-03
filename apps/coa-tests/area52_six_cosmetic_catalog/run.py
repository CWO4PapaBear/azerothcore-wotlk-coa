from pathlib import Path
import sys,struct
R=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(R/'tools/featured_catalog'))
from catalog_worker import records,render as scene
from catalog_rewards import render
from catalog_auras import AURAS
def packed(rows,width,size=None):
 size=size or width*4
 return struct.pack('<4s4I',b'WDBC',len(rows),width,size,1)+b''.join(struct.pack('<'+'I'*width,*r)+bytes(size-width*4) for r in rows)+b'\0'
legacy=next(iter(AURAS))
base='###AREA52_ARCHETYPE_ID\n86\n###AREA52_FEATURED_AURA\n1:'+str(legacy)
def record(payload):return records('86\t1\t00',lambda _:{'Category':8,'Description':base+'\n###AREA52_FEATURED_COSMETICS\n'+payload})
for payload in ('2:1,2,3,4,5,6','2:0,0,0,0,0,0','1:1,2,3'):
 result=record(payload)[86];assert result['cosmetics_version']==int(payload[0])
for bad in ('2:1,2,3','2:1,1,0,0,0,0','2:1,2,3,4,5,4294967296','3:1,2,3,4,5,6','2:1,2,3,4,5,6x','2:-1,0,0,0,0,0','2:0,0,0,0,0,0\n###AREA52_FEATURED_COSMETICS\n2:0,0,0,0,0,0'):
 try:record(bad)
 except ValueError:pass
 else:raise AssertionError(bad)
setrow=[0]*53;setrow[0]=90086
bundle=[0]*76;bundle[1]=9901086;bundle[18:23]=[999,legacy,100,200,300]
vanity=[]
for item,flag in ((100,4194306),(101,8388612),(102,8388609),(103,8388616)):
 row=[0]*76;row[1:3]=[item,flag|0x80000000];vanity.append(row)
appearances=[]
for app,item,cat in ((2000,200,17),(3000,300,33),(4000,400,25)):
 row=[0]*17;row[0:2]=[app,item];row[5]=cat;row[8]=123;appearances.append(row)
sets=packed([setrow],53);apps=packed(appearances,17);current=packed([bundle]+vanity,76,308)
try:
 render(sets,current,apps,record('2:987654321,0,0,0,0,0'),{},{})
except ValueError:pass
else:raise AssertionError('unmapped reward accepted')
legacy_output=render(sets,current,apps,record('1:100,101,102'),{},{})[1]
assert [v for v in struct.unpack_from('<24I',legacy_output,20+18*4) if v]==[999,200,300,100,101,102]
for payload in ('2:100,101,102,103,200,300','2:400,0,0,0,0,0','2:0,0,0,0,0,0'):
 selected=record(payload)
 selected[86]['incarnations']=[2000,4294967295,4294967295,4294967295]
 selected[86]['effects']=[123456,0,0,0]
 output=render(sets,current,apps,selected,{}, {'9901086':[2000,4000]})
 values=[v for v in struct.unpack_from('<24I',output[1],20+18*4) if v]
 assert values==[999]+[int(v) for v in payload[2:].split(',') if int(v)],values
 assert output[2][86]['pet']==0 and output[2][86]['hunter_pet']==0
 assert render(sets,output[1],apps,selected,{}, {'9901086':[2000,4000]})[1]==output[1]
 current=output[1]
row=[0]*28;row[1]=86
scene_args=(packed([row],28),[],packed([],8))
original=scene(scene_args[0],records('86\t1\t00',lambda _:{'Category':8,'Description':base}),scene_args[1],scene_args[2])
assert scene(scene_args[0],record('2:100,101,102,103,200,300'),scene_args[1],scene_args[2])==original
assert scene(scene_args[0],record('2:0,0,0,0,0,0'),scene_args[1],scene_args[2])==original
print('PASS catalog v1/v2 strict parsing, six rewards, explicit clear, repeated render, scene/default reward isolation')
