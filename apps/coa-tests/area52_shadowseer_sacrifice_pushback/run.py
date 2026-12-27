from pathlib import Path
import os,json,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();s=block(s,'uint32 Unit::DealDamage(')
absorbed=block(s,'        if (!damage && damagetype != DOT && cleanDamage && cleanDamage->absorbed_damage)')
zero=block(s,'    if (!damage)\n')
push=block(s,'        if (damagetype != NODAMAGE && damage && (!spellProto')
assert s.index(absorbed)<s.index(zero)<s.index(push)
native='uint32 Dispatch(Unit*attacker,Unit*victim,uint32 damage,int damagetype,CleanDamage*cleanDamage,SpellInfo const*spellProto,Spell*damageSpell){uint32*scriptHealthLeechDamage=nullptr;bool zeroedByPoolScaling=false;uint32 resolved=0;uint32*resolvedScriptHealthLeechDamage=&resolved;'+absorbed+zero+push+'return damage;}'
records=json.loads((T/'dependency-records.json').read_text());grants=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];calls=[]
for id in grants:
 r=records[str(id)]
 if r['name']!='Sacrifice':continue
 f=r['fields'];assert f[41]==4294967294 and f[204]==25 and f[95]==69 and f[110]==127 and f[40]==8
 calls.append('Run('+str(id)+','+str(f[80]+1)+');')
assert len(calls)==9
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@CASES@',''.join(calls))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS9Sacrifice ranks native UnitDealDamage absorbed-interrupt/zero-damage-return/pushback blocks inactualorder: fullyabsorbed noordinarypushback, positive overflow allowsnativepushback aftershielddepletion; DOT/self/nonplayer/periodic-noPushback/channelDestination controls andexplicitABORT_ON_DMGexception. Damageinput is compositionaloutput contract ofseparatelyexecutedallranknativeabsorbstage; cast/aura/packet/rage services adapted. Actual25percenthealthcost andcannotselfkill admission verifiedpetresourcefinal; no extra shield-cost handlerinvented.')
