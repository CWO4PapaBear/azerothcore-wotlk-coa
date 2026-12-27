from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());members=[tuple(map(int,line.split())) for line in (scope/'sql/groups.tsv').read_text().splitlines()];rules=dict(tuple(map(int,line.split())) for line in (scope/'sql/stack_rules.tsv').read_text().splitlines());assert rules[1122]==3
assert {id for group,id in members if group==1122}=={2825,10060,12472,32182}
setup=[]
for id in [2825,32182,10060,12472]:
 r=records[str(id)]['fields'];slot=next(i for i in range(3) if r[95+i]==65);amount=r[80+slot]+r[74+slot];setup.append('{auto&s=manager.rows['+str(id)+'];s.Id='+str(id)+';s.amount='+str(amount)+';s.castIndex='+str(slot)+';s.types={'+','.join(map(str,r[95:98]))+'};}')
for id in [31584,31585,31586,10060]:
 r=records[str(id)]['fields'];slot=next(i for i in range(3) if r[95+i]==72);amount=(r[80+slot]^0x80000000)-0x80000000+r[74+slot];assert amount in [-2,-4,-6,-20] and r[110+slot]==126
 setup.append('Cost('+str(id)+','+str(amount)+');')
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();functions='\n'.join(block(unit,k) for k in ['int32 Unit::GetHighestExclusiveSameEffectSpellGroupValue(','void Unit::ApplyCastTimePercentMod(','void Unit::ApplyAttackTimePercentMod('])+'\n'+'\n'.join(block(effects,k) for k in ['void AuraEffect::HandleModCastingSpeed(','void AuraEffect::HandleModMeleeRangedSpeedPct(','void AuraEffect::HandleModPowerCostPCT('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FUNCTIONS@',functions).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Bloodlust/Heroism/IcyVeins/PowerInfusion native amounts and capturedgroup1122rule3membership; whole native exclusive-same-effect selector->casting/attack aura handlers->cast-speed and all3attack-time/timer native consumers, strongest/equal/lower/removal/restoration/mode/instant controls. Whole native MindMastery2/4/6 and PowerInfusion20%mana-school aura handler all7schools, apply/remove/mode and independent retained modifiers. SQLgroup construction/effect-membership map and low-level unitfields/math transport adapted; native group construction reused from unchanged accepted scoped1122 evidence; final cast delivery separate.')
