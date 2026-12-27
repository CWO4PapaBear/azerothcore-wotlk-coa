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
for id,slot,base in [(920237,0,1000),(920359,0,10),(916266,0,9),(916266,1,100),(947509,0,8),(947509,0,14),(947509,0,20),(965385,0,100),(965385,1,60000)]:
 r=records[str(id)]['fields'];aura=r[95+slot];op=r[110+slot];amount=(r[80+slot] if r[80+slot]<2**31 else r[80+slot]-2**32)+r[74+slot]
 for n in range(4):
  value=amount*n;expected=base+value if aura==107 else base*(1+value/100)
  cases.append('{auto actual=player.calc('+str(op)+','+str(base)+',{{'+','.join(map(str,[aura,value,id,op]))+'}});assert(close(actual,'+str(expected)+'));}')
 cases.append('assert(close(player.calc('+str(op)+','+str(base)+',{}),'+str(base)+'));')

for ids,slot in [([20237,20238,20239],0),([20359,20360,20361],0)]:
 for rank,id in enumerate(ids,1):
  r=records[str(id)]['fields'];aura=r[95+slot];op=r[110+slot]
  amount=(r[80+slot] if r[80+slot]<2**31 else r[80+slot]-2**32)+r[74+slot]
  expected_amount=rank*(4 if ids[0]==20237 else 2 if slot==0 else 5)
  assert amount==expected_amount and aura in [107,108]
  for base in [0,10,137,1000]:
   expected=base+amount if aura==107 else base*(1+amount/100)
   cases.append('{assert(close(player.calc('+str(op)+','+str(base)+',{{'+','.join(map(str,[aura,amount,id,op]))+'}}),'+str(expected)+'));}')
   cases.append('assert(close(player.calc('+str(op)+','+str(base)+',{}),'+str(base)+'));')

code+='int main(){Player player;'+''.join(cases)+'}'
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native targeted-modifier lambda/final arithmetic for actual5rare data: Healing2/4/6%, Sanctified+2/4/6points, Elemental20/40/60%, Aegis10/20/30% on8/14/20basis, ImprovedBeacon-30/60/90%cost and+20/40/60sec; zero/removal controls. Target admission/stack creation separately executed; float calculation endpoint used, integer final effect rounding separately required.')
