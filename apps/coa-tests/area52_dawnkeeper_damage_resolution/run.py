from pathlib import Path
import re,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
native='\n'.join(block(s,k) for k in ['int32 Unit::GetTotalCritDamageBonusAuraModifier(','uint32 Unit::SpellCriticalDamageBonus(','void Unit::CalculateSpellDamageTaken('])
defs=(root/'src/server/game/Spells/SpellDefines.h').read_text()+(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Entities/Unit/Unit.h').read_text()
names=set(re.findall(r'\b(?:SPELL_[A-Z0-9_]+|SPELLMOD_[A-Z0-9_]+|CR_CRIT_TAKEN_[A-Z]+)\b',native))
names={n for n in names if not n.startswith('SPELL_SCHOOL_MASK_')}
constants=[block(defs,'enum AscensionConditionalCombatModifier')+';',block(defs,'enum SpellSchools')+';',block(defs,'enum SpellSchoolMask')+';']
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name
 constants.append('constexpr unsigned '+name+'='+m[1]+';')
import os,json
scope=Path(os.environ['DAWNKEEPER_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id,row in records.items():
 f=row['fields']
 if f[71]==2 and f[208]==6:
  cases.append('{info.Id='+id+';info.school='+str(f[225])+';info.DmgClass='+str(f[213])+';for(unsigned base:{1u,100u,1000u})for(bool crit:{false,true}){SpellNonMeleeDamage hit{&target,&caster,info.school};caster.CalculateSpellDamageTaken(&hit,base,&info,BASE_ATTACK,crit);assert(hit.damage==(crit?base+base/2:base));}}')
assert cases
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CASES@',''.join(cases)).replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS captured Dawnkeeper Priest damage records and full native SpellCriticalDamageBonus/GetTotalCritDamageBonusAuraModifier/CalculateSpellDamageTaken: magic baseline1.5, LightningMastery50%=>2.25, school/class filtering, removal, all damage classes, reflected/self/inherited resilience guards, physical armor/block/criticalblock ordering and final absorb/resist/negative/dead controls. Armor/resilience/absorb storage/script hooks are explicit adapters; native armor/DR consumers separately qualify. No live combat/log claim.')
