from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Entities/Player/Player.cpp').read_text();source=source[source.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=source.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=source[a:source.index('\n}',a)];records=json.loads((scope/'dependency-records.json').read_text());tests=[]
for id,amount in [(54274,-8),(54276,-17),(54277,-25)]:
 r=records[str(id)]['fields'];assert r[36]==3
 for slot in (0,1):assert r[95+slot]==108 and (r[80+slot]^0x80000000)-0x80000000+1==amount
 for mods in [f'{{{{107,2000,414494,10}},{{108,{amount},{id},10}}}}',f'{{{{108,{amount},{id},10}},{{107,2000,414494,10}}}}']:
  expected=2000*(100+amount)/100;tests.append(f'assert(close(player.calc(10,0,{mods}),{expected}));')
  tests.append(f'AscensionFreePick::enabled=false;assert(close(player.calc(10,0,{mods}),2000));AscensionFreePick::enabled=true;')
 tests.append(f'assert(close(player.calc(21,1500,{{{{108,{amount},{id},21}}}}),{1500*(100+amount)/100}));')
tests.append('assert(close(player.calc(10,0,{{107,2000,414494,10}}),2000));assert(close(player.calc(10,0,{}),0));')
code=(root/'apps/coa-tests/area52_shadowseer_rare_modifiers/harness.cpp').read_text().replace('bool Applies(void*){return true;}','bool enabled=true;bool Applies(void*){return enabled;}').replace('bool MatchesSpellInteraction(int,int){return false;}','bool MatchesSpellInteraction(int a,int b){return a==b;}').replace('spellId=0','spellId=17877').replace('@LAMBDA@',block(source,'auto calculateSpellMod =')+';').replace('@END@',end+chr(10)+chr(32)*4).replace('@TESTS@',''.join(tests))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native Dusk+Backdraft arithmetic in both modifier orders: actual8/17/25% reductions convert2seconds to1840/1660/1500ms, GCD1500to1380/1245/1125ms; no buff/no mods/othermode controls. Actual native lambda/finalizer and captured helper data; target eligibility and charge event lifecycle separately tested.')
