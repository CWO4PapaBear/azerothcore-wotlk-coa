from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def block(m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
cases=[]
for row in json.loads(Path(__file__).with_name('records.json').read_text()):
 r=row['record'];signed=lambda n:n-2**32 if n>=2**31 else n
 for j in range(3):
  if r[71+j]==6 and r[95+j] in [22,124]:cases.append('Run(%d,%d,%d);'%(r[95+j],signed(r[80+j])+signed(r[74+j]),r[110+j]))
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ARMOR@',block('void AuraEffect::HandleAuraModResistance(')).replace('@RAP@',block('void AuraEffect::HandleAuraModRangedAttackPower(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact selectedMark/Gift armor/resistance andHawk/Dragonhawk RAP nativehandlers: allrank amounts, schoolmask, apply/remove, strongestarmorgroup suppression, handlerphase andwandclass controls. Groupmembership/linked dodge/exclusivity and acquisition traced separately.')
