from pathlib import Path
import json,os,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((T/'dependency-records.json').read_text());grants=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];cases=[]
for id in grants:
 r=records[str(id)]
 if r['name']!='Sacrifice':continue
 f=r['fields'];indices=[i for i in range(3) if f[71+i]==6 and f[95+i]==69];assert len(indices)==1
 i=indices[0];capacity=f[80+i]+1;school=f[110+i];assert capacity>0 and school==127
 cases.append('RunSacrifice('+str(id)+','+str(capacity)+');')
assert cases
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=unit.index('    AuraEffectList vSchoolAbsorbCopy(');b=unit.index('    // absorb by mana cost',a)
base=(ROOT/'apps/coa-tests/area52_shadowseer_ward_threat/harness.cpp').read_text()
base=base[:base.index('int main()')]
base=base.replace('@ABSORB@',unit[a:b]).replace('@WARD@','').replace('@MODIFY@','').replace('@THREAT@','')
base=base[:base.index('void RunAbsorb(')]
base+=r"""void RunSacrifice(unsigned id,int capacity){for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,127u})for(unsigned damage:{0u,1u,unsigned(capacity),unsigned(capacity+1)}){Unit owner,pet;AuraEffect shield;shield.id=id;shield.school=127;shield.amount=capacity;owner.absorbs={&shield};SpellInfo info;DamageInfo hit{damage,0};notifications=0;Absorb(&owner,&pet,&info,school,hit);unsigned expected=std::min(damage,unsigned(capacity));assert(hit.absorb==expected&&hit.amount==damage-expected&&shield.amount==capacity-int(expected));assert(shield.aura.active==(expected<unsigned(capacity)));assert(notifications==unsigned(bool(damage)));if(notifications)assert(lastId==id&&lastCaster==7);}}
int main(){"""+''.join(cases)+'}'
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(base);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS Sacrifice all frozen granted ranks native complete school absorb loop; aura lifecycle, log transport and script hooks adapters. Does not cover cost, pushback, dummy or kill semantics.')
