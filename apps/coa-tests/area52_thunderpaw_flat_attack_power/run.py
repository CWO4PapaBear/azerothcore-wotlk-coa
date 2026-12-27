from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(source,key):
 a=source.index(key);b=source.index('{',a)+1;depth=1
 while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
native=''.join(block(source,key) for key in ['void AuraEffect::HandleAuraModAttackPower(','void AuraEffect::HandleAscensionModAttackPowerFlat(','void AuraEffect::HandleAuraModRangedAttackPower('])
records=json.loads((scope/'dependency-records.json').read_text());cases=[];covered=[]
for id,record in records.items():
 r=record['fields']
 for slot in range(3):
  if r[95+slot] not in [99,124,344]:continue
  amount=r[80+slot]-(4294967296 if r[80+slot]>=2147483648 else 0)+r[74+slot]
  covered.append((id,slot,amount,r[95+slot]));cases.append('Run('+str(amount)+','+str(r[95+slot])+');')
assert all(any(id==str(rank) for id,slot,amount,kind in covered) for rank in [99,1735,9490,9747,9898,26998,48559,48560])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual three flatAP/RAP consumers for captured closure records, including all8DemoralizingRoar ranks; exact signed amounts, apply/remove, handler mode, wand-RAP exclusion and unrelated modifiers preserved. Final stat recomputation and aura-group install services adapted; native Demo/Weakness group loader separately verified. Records:',covered)
