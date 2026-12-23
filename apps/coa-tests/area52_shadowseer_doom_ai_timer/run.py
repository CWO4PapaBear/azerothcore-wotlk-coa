
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/AI/SmartScripts/SmartScript.cpp').read_text();header=(R/'src/server/game/AI/SmartScripts/SmartScriptMgr.h').read_text();enums='\n'.join(block(header,'enum '+name+chr(10))+';' for name in ['SMART_EVENT','SMART_ACTION','SmartScriptType'])
native='\n'.join(block(s,'void SmartScript::'+name+'(') for name in ['InitTimer','RecalcTimer','UpdateTimer','RaisePriority'])
rows=json.loads((T/'doom-ai-world-current.json').read_text())['cloud']['rows']['smart'];cases=[]
for row in rows:
 assert row[:2]==[11859,0] and row[6]==100 and row[12]==11 and row[14:19]==[0]*5 and row[19] in [1,2]
 cases.append('Run('+','.join(map(str,[row[4],*row[8:12],row[13]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual4Doomguard SmartAI rows with full native Init/Recalc/UpdateTimer/RaisePriority: earliest/latest RNG bounds, exact-boundary next-tick dispatch, repeat interval, combat/phase gates, casting deferral and priority reset. ProcessEvent/action/target and world allocation are adapters here; this suite alone does not qualify full AI.')
