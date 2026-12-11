from pathlib import Path
import sys,struct
R=Path(sys.argv[1])
sys.path.insert(0,str(R/'tools/featured_catalog'))
from catalog_worker import records,render as scene
from catalog_rewards import render

def packed(rows,width,size=None):
    size=size or width*4
    return struct.pack('<4s4I',b'WDBC',len(rows),width,size,1)+b''.join(struct.pack('<'+'I'*width,*r)+bytes(size-width*4) for r in rows)+b'\0'

def record(value):
    text='###AREA52_ARCHETYPE_ID\n139\n###AREA52_FEATURED_COSMETICS\n2:0,0,0,0,0,0'
    if value is not None:text+='\n###AREA52_FEATURED_COMBAT_PET\n1:'+str(value)
    return records('139\t2\t00',lambda _:{'Category':8,'Description':text})

sr=[0]*53;sr[0]=90139
vr=[0]*76;vr[1]=9901139
preview=[0]*28;preview[1]=139;preview[13]=6554
for choice,expected in ((None,0),(0,0),(1042,1042),(24747,24747),(35189,35189),(6554,9906554),(4294967295,9906554)):
    data=record(choice)
    output=render(packed([sr],53),packed([vr],76,308),packed([],17),data,{}, {})
    assert output[2][139]['hunter_pet']==expected,(choice,output[2])
    assert not any(struct.unpack_from('<24I',output[1],20+72)), 'Pet inserted into item reward slots'
    assert render(packed([sr],53),output[1],packed([],17),data,{}, {})[1]==output[1]
    preview_out=scene(packed([preview],28),data,[],packed([],8))[0]
    assert struct.unpack_from('<I',preview_out,20+13*4)[0]==(6554 if choice in (None,4294967295) else choice)
for bad in ('74491','-1','4294967296','6554x'):
    try:record(bad)
    except ValueError:pass
    else:raise AssertionError(bad)
print('PASS catalog combat pets/default/none, old six-slot compatibility, malformed rejection and idempotence')
