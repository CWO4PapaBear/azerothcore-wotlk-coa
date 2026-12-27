from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();source=block(source,'void AuraEffect::HandleShapeshiftBoosts(');native=block(source,'            if (HotWSpellId)')
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for rank,id in enumerate([17003,17004,17005],1):
 r=records[str(id)]['fields'];assert r[95]==137 and r[110]==3 and r[80]+r[74]==3*rank and r[81]+r[75]==r[82]+r[76]==2*rank
 cases.append('Run('+','.join(map(str,[id,rank*3,rank*2]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Heart of the Wild form helper selection/amount: all3actual ranks advertise2/4/6AP orStamina, preserve3/6/9Int and legacyInt/2 outsideArea52; Bear/DireBear/Cat, wrongicon/stat/form and nullowner controls. Rank changes, cleanup and actual helper stat consumers separate gates.')
