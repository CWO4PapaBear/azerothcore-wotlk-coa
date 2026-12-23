
from pathlib import Path
import os,json,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/AI/SmartScripts/SmartScript.cpp').read_text();h=(R/'src/server/game/AI/SmartScripts/SmartScriptMgr.h').read_text();a=s.index('        case SMART_ACTION_CAST:');action=s[a:s.index('        case SMART_ACTION_SELF_CAST:',a)];a=s.index('        case SMART_TARGET_SELF:');target=s[a:s.index('        case SMART_TARGET_HOSTILE_SECOND_AGGRO:',a)]
b=(T/'dbc/SpellRange.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);ranges={struct.unpack_from('<I',b,20+i*z)[0]:struct.unpack_from('<4f',b,24+i*z) for i in range(n)}
records=json.loads((T/'dependency-records.json').read_text());rows=json.loads((T/'doom-ai-world-current.json').read_text())['cloud']['rows']['smart'];cases=[]
for row in rows:
 id=row[13];r=records[str(id)]['fields'];radius=ranges[r[46]];cases.append('Run('+','.join(map(str,[id,row[19],radius[0],radius[2]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FLAGS@',block(h,'enum SmartCastFlags')+';').replace('@ACTION@',action).replace('@TARGET@',target).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS complete native SMART_ACTION_CAST and native SELF/VICTIM selection for4actual Doomguard rows: spell IDs/current range records, target routing, empty/no victim, out-of-range/LOS and cast-result retry controls. Geometry, power lookup and spell cast transport adapted; spell payload and timers tested separately.')
