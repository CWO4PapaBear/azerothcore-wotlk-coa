from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Player/Player.cpp').read_text();s=s[s.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=s.index('    if (shadowReach > similarRange)');tail=s[a:s.index('\n}',a)]
code=(root/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text().split('int main()')[0];code=code.replace('@LAMBDA@',block(s,'auto calculateSpellMod =')+';').replace('@END@',tail+'\n')
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id,slot,bases,stacks in [(i,j,[0,100,137,3000],range(4)) for i in [63731,63735,63734] for j in [0,1]]+[(31834,0,[0,100,137,3000],range(2))]+[(i,1,[0,10,30,40],range(2)) for i in [27789,27790,827790]]:
 r=records[str(id)]['fields'];aura=r[95+slot];op=r[110+slot];amount=(r[80+slot] if r[80+slot]<2**31 else r[80+slot]-2**32)+r[74+slot]
 for base in bases:
  for n in stacks:
   value=amount*n
   expected=max(0,base+value) if aura==107 else base*(1+value/100)
   cases.append('{assert(close(player.calc('+str(op)+','+str(base)+',{{'+','.join(map(str,[aura,value,id,op]))+'}}),'+str(expected)+'));}')
code+='int main(){Player player;'+''.join(cases)+'}'
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact native modifier lambda/final arithmetic: Serendipity5/10/15%perstack1..3 cast/cost, Grace500ms clamp-to-zero, HolyReach7/14/20%radius and absent controls. Target admission tested separately; float consumer endpoint and integer truncation exercised at integral fixtures.')
