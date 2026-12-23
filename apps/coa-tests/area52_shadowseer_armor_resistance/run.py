from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();header=(root/'src/server/game/Entities/Unit/Unit.h').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text();auradefs=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
enums='\n'.join(block(header,'enum '+name)+';' for name in ['UnitMods','UnitModifierFlatType','UnitModifierPctType']);enums+='\n'.join(block(defs,'enum '+name)+';' for name in ['Stats','Powers','SpellSchools']);enums+=block(auradefs,'enum AuraEffectHandleModes')+';'
native='\n'.join(block(unit,key) for key in ['bool Unit::HandleStatFlatModifier(','void Unit::UpdateUnitMod(','SpellSchools Unit::GetSpellSchoolByAuraGroup(','Stats Unit::GetStatByAuraGroup(','Powers Unit::GetPowerTypeByAuraGroup(','int32 Unit::GetHighestExclusiveSameEffectSpellGroupValue(']);native+='\n'+block(stats,'void Player::UpdateArmor(')+'\n'+block(stats,'void Player::UpdateResistances(')+'\n'+block(aura,'void AuraEffect::HandleAuraModResistance(')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());cases=[];armor=next(row for row in q if row['key']=='ability:2713')['all_ranks'];groups={int(line.split('\t')[1]) for line in (scope/'sql/groups.tsv').read_text().splitlines()};assert not groups.intersection(armor)
for row in q:
 if row['key'] not in ['ability:2713','ability:2765']:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];assert r[71]==6 and r[95]==22 and r[77]==0;amount=r[80]-(4294967296 if r[80]>=2147483648 else 0)+r[74];cases.append('Run('+','.join(map(str,[id,amount,r[110]]))+');')
constants=[]
for name in ['MAX_SPELL_SCHOOL','SPELL_AURA_MOD_BASE_RESISTANCE_PCT','SPELL_AURA_MOD_RESISTANCE_OF_STAT_PERCENT','CLASS_GUARDIAN','MAX_ITEM_SUBCLASS_ARMOR']:
 source=auradefs+defs+(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text();m=re.search(r'\b'+name+r'\s*(?:=\s*)?(\d+)',source);assert m,name;constants.append('constexpr int '+name+'='+m[1]+';')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@CONSTANTS@',''.join(constants)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all10native DemonSkin/Armor and5CurseElements flatresistance effects via whole HandleAuraModResistance ->HandleStatFlatModifier ->UpdateUnitMod ->native PlayerUpdateArmor/UpdateResistances and native school/mod mappings. Armoramount/physicalonly, Curse-negative sixmagicschools/nophysical, exactDBC perlevel0/basevalues, mode/apply/remove/noStatModification/independentflat/pct/itemarmor/Agility and invalidmodifier controls; armor noSQLgroup and fullnative highestselector emptybounds. Itemsubclass/stat-from-stat/list/storage/update APIs adapted; native damage mitigation and healing intake qualified separately.')
