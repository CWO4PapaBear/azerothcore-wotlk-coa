from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
tick=extract(source,'void AuraEffect::HandlePeriodicDamageAurasTick(')
crit=extract(source,'float AuraEffect::CalcPeriodicCritChance(')
definitions=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text()+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()+(root/'src/server/game/Entities/Unit/UnitDefines.h').read_text()
definitions+=(root/'src/server/game/Entities/Unit/Unit.h').read_text()
names=set(re.findall(r'\b(?:SPELL_AURA|SPELL_ATTR[0-9]|SPELL_EFFECT|SPELL_DAMAGE_CLASS|PROC_FLAG|PROC_EX|SPELLFAMILY|FORM|INVTYPE|CR)_[A-Z0-9_]+',tick+crit))
constants=[extract(definitions,'enum SpellSchools')+';',extract(definitions,'enum SpellSchoolMask')+';']
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',definitions);assert m,name
 constants.append('constexpr uint32 '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text())
ids={id for row in queue if row['kind']=='ability' for id in row['all_ranks']}
ids.update([47960,61291,954963,954964,954965,954966,954967]);cases=[]
for id in sorted(ids):
 r=records[str(id)]['fields']
 for slot in range(3):
  if r[71+slot]!=6 or r[95+slot]!=3:continue
  cases.append('Run('+','.join(map(str,[id,slot,r[208],r[213],r[225],*r[209:212]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@TICK@',tick).replace('@CRIT@',crit).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native HandlePeriodicDamageAurasTick and CalcPeriodicCritChance for',len(cases),'selected/native DOT effect records: positive/zero/negative snapshot, done/taken scaling isolation, dead/immune/totem rejection, absorb/resist/fullabsorb, crit permission and reduction, overkill, health loss, combat log and periodic proc/result payloads. Health, mitigation, hooks and RNG are explicit adapters; actual coefficient/base/timer/critical/mitigation formulae qualified separately. No live realm.')
