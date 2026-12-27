from pathlib import Path
import json,os,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();stats=(R/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();auras=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();native=block(unit,'float Unit::MeleeSpellMissChance(')+'\n'+block(auras,'void AuraEffect::HandleModHitChance(')+'\n'+block(stats,'void Player::UpdateMeleeHitChances(')+'\n'+block(stats,'void Player::UpdateRangedHitChances(')
r=json.loads((T/'dependency-records.json').read_text());calls=[]
for id,v in r.items():
 if v['name']!='Suffering':continue
 f=v['fields']
 if f[72]!=6:assert f[96]==0;continue
 assert f[96]==54 and f[40]==8
 amount=(f[81]^0x80000000)-0x80000000+f[75];assert amount==-10;calls.append('Run('+id+','+str(amount)+');')
assert len(calls)==4
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(calls))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS actualSuffering ranks5-8 aura54 minus10hit: whole nativeHandleModHitChance, PlayerUpdateMelee/RangedHit andUnitMeleeSpellMissChance, NPC/player melee/offhand/ranged/autos/specials/otherbonus/removal/modes/noMissattribute. Lower4ranks explicitlynohitdebuff. Native15secdurationdata and generictimers separate; level/rating/realm/aura lookup and field storage adapted.')
