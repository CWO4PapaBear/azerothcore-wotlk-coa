from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();obj=(root/'src/server/game/Entities/Object/Object.cpp').read_text();header=(root/'src/server/game/Entities/Unit/Unit.h').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text();ad=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();si=(root/'src/server/game/Spells/SpellInfo.h').read_text()
enums='\n'.join(block(defs,'enum '+name)+';' for name in ['SpellSchools','SpellSchoolMask','Stats']);enums+='\n'.join(block(header,'enum '+name)+';' for name in ['UnitMods','UnitModifierFlatType','UnitModifierPctType'])
native='\n'.join(block(unit,key) for key in ['static bool UsesLinearMonsterResistance(','float Unit::GetEffectiveResistChance(','uint32 Unit::GetResistance(SpellSchoolMask mask) const']);native+='\n'+block(stats,'void Player::UpdateResistances(')+'\n'+block(obj,'void Object::SetStatInt32Value(')
names=['SPELL_AURA_MOD_TARGET_RESISTANCE','SPELL_AURA_MOD_RESISTANCE_OF_STAT_PERCENT','SPELL_ATTR0_CU_BINARY_SPELL'];constants=[]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs+ad+si);assert m;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());cases=[]
for id in next(row for row in q if row['key']=='ability:2765')['all_ranks']:
 r=records[str(id)]['fields'];amount=r[80]-4294967296+r[74];assert r[95]==22 and r[110]==126 and amount<0;cases.append('Run('+str(amount)+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@CONSTANTS@',''.join(constants)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all5Curse resistance amounts through native PlayerUpdateResistances ->ObjectSetStatInt32Value nonnegative storage ->whole GetResistance mixed-school minimum and GetEffectiveResistChance/UsesLinearMonsterResistance. All6magicschools+hybrid,0/10/100/1000base,1/60/80levels, player/NPC/controlledcreature, enabled/disabledlinear config, penetration0/20/200, exact independent normal/linear reference and noOwner controls. Config representative1resist/level,10resist/percent,75%cap; classic/locallevel/world/field transport adapters explicit, no liveconfig or final RNG mitigation claim; nativehandler/modifier delta qualified separately.')
