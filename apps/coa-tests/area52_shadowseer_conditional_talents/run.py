from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
start=unit.index('        bool const area52Embrace');embrace=unit[start:unit.index('        switch',start)]
damage=unit[unit.index('            case 6917:'):unit.index('            // Soul Siphon',unit.index('            case 6917:'))]
health=unit[unit.index('            case 6916:'):unit.index('            case 5481:',unit.index('            case 6916:'))]
faith=unit[unit.index('            // Twisted Faith'):unit.index('            case 417801:',unit.index('            // Twisted Faith'))]
priest=unit.index('        case SPELLFAMILY_PRIEST:\n            // Mind Flay')
mindflay=extract(unit[priest:],'            if (spellProto->SpellFamilyFlags[0] & 0x800000)')
records=json.loads((scope/'dependency-records.json').read_text());setup=[];tests=[]
roots={id:first for first,id,rank in json.loads((scope/'ranks-effective-shadowseer.json').read_text())}
for key,record in records.items():
 id=int(key);r=record['fields'];damaging=2 in r[71:74] or any(r[71+i]==6 and r[95+i] in [3,53] for i in range(3))
 periodic=any(r[71+i]==6 and r[95+i] in [3,53] for i in range(3))
 setup.append('spells['+key+']={'+key+','+str(r[208])+','+str(r[225])+',{'+','.join(map(str,r[209:212]))+'}};spells['+key+'].root='+str(roots.get(id,id))+';spells['+key+'].AttributesEx6='+str(r[10])+'u;spells['+key+'].damaging='+str(damaging).lower()+';spells['+key+'].periodic='+str(periodic).lower()+';')
for id in [47198,47199,47200]:
 r=records[str(id)]['fields'];assert r[95:97]==[112,112]
 for slot in [0,1]:
  mask=r[122+slot*3:125+slot*3]
  if slot==1:mask[0]|=0x4000
  amount=(r[80+slot]^0x80000000)-0x80000000+1
  tests.append('RunDeath('+','.join(map(str,[id,slot,r[208],r[110+slot],amount,*mask]))+');')
for id in [47573,47577,47578]:
 r=records[str(id)]['fields']
 for slot in [1,2]:
  amount=(r[80+slot]^0x80000000)-0x80000000+1
  tests.append('RunFaith('+','.join(map(str,[id,slot,r[208],r[110+slot],amount,*r[122+slot*3:125+slot*3]]))+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@AFFECTED@',extract(info,'bool SpellInfo::IsAffected(')).replace('@AURA@',extract(effects,'bool AuraEffect::IsAffectedOnSpell(')).replace('@VALIDATE@',extract(info,'bool SpellInfo::ValidateAttribute6SpellDamageMods(')).replace('@DAMAGE@',damage).replace('@MINDFLAY@',mindflay).replace('@EMBRACE@',embrace).replace('@HEALTH@',health).replace('@FAITH@',faith).replace('@SETUP@','\n'.join(setup)).replace('@CASES@','\n'.join(tests))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS native aura-family admission and exact Unit::SpellDamageBonusDone conditional branches: DeathsEmbrace3ranks20/35inclusive boundaries, Shadow school including Priest roots and unrelated negatives; TwistedFaith3ranks ownSWP eligibility for named Mind/SWD abilities, wrong caster/aura/target. Native standard DeathsEmbrace mask correction applied before tests. Health-state and unrelated custom-family services adapted; mana-return gate separate.')
