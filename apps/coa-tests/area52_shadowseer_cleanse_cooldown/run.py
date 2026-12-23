from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Player/Player.cpp').read_text();native=block(s,'    if (spell && !itemId && !infinityCooldown && AscensionFreePick::Applies(this) && HasSpell(84867))');records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id in [527,988,4987,172]:
 r=records[str(id)]['fields'];cases.append('Run('+','.join(map(str,[id,r[29],r[30]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native PlayerAddSpellAndCategoryCooldowns Spiritguard/switch: captured527/988category6000 and4987personal6000 ->3000 for ownedactiveSpirit, unchanged6000 for selectedIntellect/removal/otherrealm/noSpell/item/infinite; independentrec/category0/1/2999/3000/6000 clamps, packetrequest, unrelatedspell/clearflag isolation. Actualdispatch/expiry/ordinaryrank/lifecycle separatelynative-qualified; HasSpell active-spec and time/packet transport adapted.')
