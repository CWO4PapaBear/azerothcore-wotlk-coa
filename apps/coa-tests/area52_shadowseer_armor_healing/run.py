from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();native='\n'.join(block(unit,key) for key in ['uint32 Unit::SpellHealingBonusTaken(','int32 Unit::GetMaxPositiveAuraModifier(AuraType auraType, std::function','int32 Unit::GetMaxNegativeAuraModifier(AuraType auraType, std::function','int32 Unit::GetMaxPositiveAuraModifier(AuraType auraType) const','int32 Unit::GetMaxNegativeAuraModifier(AuraType auraType) const'])
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/coa/AscensionConditionalCombat.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text()+(root/'src/server/game/Spells/SpellInfo.h').read_text();constants=[]
names=set(re.findall(r'\b(?:SPELL_AURA|SPELL_ATTR[0-9]+|SPELL_DAMAGE_CLASS|SPELLFAMILY|SPELLMOD|SPELL_EFFECT)_[A-Z0-9_]+\b',native))
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());q=json.loads((scope/'queue.json').read_text());cases=[]
for id in next(row for row in q if row['key']=='ability:2713')['all_ranks']:
 r=records[str(id)]['fields'];assert r[72]==6 and r[96]==118 and r[111]==127 and r[81]+r[75]==5;cases.append('Run('+str(id)+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@',''.join(constants)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all10native DemonSkin/Armor +5%healingreceived via whole native SpellHealingBonusTaken and actual strongestpositive/negative predicate/default overloads. Allschool127, none/magicclasses, direct/periodic, self/other,0/1/100/1000 payloads; duplicate/equal/lower nonstack, stronger10 replaces, independent negative50% multiplies, removalrestores, ignoredpositive/inheritedresolved controls. Otheraura/coefficient/casterheal/DB/transport services neutral outside assigned5% path; no liveclaim.')
