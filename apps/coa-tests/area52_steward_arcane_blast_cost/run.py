from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Player/Player.cpp').read_text();s=s[s.index('void Player::ApplyTargetedSpellModTrackingDamage('):]
a=s.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=s[a:s.index('\n}',a)]
code=Path(__file__).with_name('arcane-blast-cost-harness.cpp').read_text().replace('@LAMBDA@',extract(s,'auto calculateSpellMod =')+';').replace('@END@',end)
r=json.loads(Path(__file__).with_name('arcane-blast-stack-record.json').read_text())['record']
assert r[96]==108 and r[81]+1==150 and r[111]==14
cases=[]
for stacks in range(5):
 value=(r[81]+1)*stacks
 cases.append(f'assert(close(player.calc(14,100,{{{{108,{value},36032,14}}}}),{100+value}));')
 cases.append(f'assert(close(player.calc(14,0,{{{{108,{value},36032,14}}}}),0));')
cases.append('assert(close(player.calc(14,100,{}),100));')
code=code.replace('@TESTS@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Player percentage cost modifier consumer for Arcane Blast36032 zero through4stacks:100/250/400/550/700 percent basecost, freecost remainsfree and modifier removal restoresbase. Aura aggregation and mask dispatch are separate; actual consumer lambda and final arithmetic are extracted unchanged.')
