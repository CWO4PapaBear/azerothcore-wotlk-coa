from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(source,key):
 a=source.index(key);b=source.index('{',a)+1;depth=1
 while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
s=(root/'src/server/coa/Area52Thunderpaw.inc').read_text()
native=''.join(block(s,key) for key in ['bool AuthorizedVoltaicBite(','void SpendVolatileDischarge(','float DischargeMultiplier(','void GenerateVolatileDischarge('])
spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
a=spell.index('        case SPELLVALUE_AREA52_VOLATILE_DISCHARGE_SNAPSHOT:');b=spell.index('            break;',a)
setter=spell[a:b+len('            break;')]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
scale=block(unit,'        if (cast && cast->GetCaster() == this &&')
records=json.loads((scope/'dependency-records.json').read_text());ranks=json.loads((scope/'support-scope/ranks-effective-cloud.json').read_text())
setup=[]
for first,id,rank in ranks:
 if first not in [421,92826,92830]:continue
 r=records[str(id)]['fields'];setup.append('manager.rows['+str(id)+']={'+str(id)+',nullptr,{{'+str(r[116])+','+str(r[117])+','+str(r[118])+'}}};manager.roots['+str(id)+']='+str(first)+';')
for first in [421,92826,92830]:
 ids=[id for rootid,id,rank in ranks if rootid==first]
 for a,b in zip(ids,ids[1:]):setup.append('manager.rows['+str(a)+'].next=&manager.rows['+str(b)+'];')
assert records['92832']['fields'][208]==11 and records['92832']['fields'][49]==6
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SETUP@',''.join(setup)).replace('@SETTER@',setter).replace('@SCALE@',scale)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Lei Shen spending/generation/multiplier functions: all8Bite helper/wrapper rank pairings, all8knownCL ranks, thresholds0..6 checked before Bite charge, unknown/unauthorized rejection, current owned ThunderHide conversion and255charge cap, failed cast stack restoration, 3/21/85 reentrant ChainLightning hit generations, original discharge damage snapshot distinct from new charges. Native aura storage/cast service/active ownership adapted; actual native stack consumer and ownership path separately checked. Full native hit/mitigation/packet timing not claimed.')
