from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();header=(root/'src/server/game/Spells/Spell.h').read_text();records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id,reduce in [(18135,33),(18136,66),(818136,100),(15260,33),(15327,66),(15328,100)]:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==149 and r[80]+1==reduce;cases.append('Check('+str(reduce)+');')
for id,amount in [(15260,-2),(15327,-4),(15328,-6)]:
 r=records[str(id)]['fields'];assert r[96]==72 and (r[81]^0x80000000)-0x80000000+1==amount and r[111]==126;cases.append('Cost('+str(id)+','+str(amount)+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@DELAY@',block(spell,'void Spell::Delayed(')).replace('@CHANNEL@',block(spell,'void Spell::DelayedChannel(')).replace('@LIMIT@',block(header,'    bool isDelayableNoMore()')).replace('@COST@',block(effects,'void AuraEffect::HandleModPowerCostPCT(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all3Intensity/ShadowFocus ranks actual aura14933/66/100%: whole native Delayed/DelayedChannel, exact cast/channel loss, twohitlimit, timer clamps, noPushback/invalidstate/nullcaster and stackedcap controls; actual landed same-owner aura and dynamicobject channel delay dispatch. Whole native ShadowFocus schoolcost72 apply/remove all6magic schools -2/-4/-6%, physical excluded and amount-mode gate; CalcPowerCost multiplication separate current power evidence. Network/actor aura container services adapted.')
