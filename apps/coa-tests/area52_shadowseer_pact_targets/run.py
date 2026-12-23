from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();spell=(root/'src/server/game/Spells/Spell.cpp').read_text();defs=(root/'src/server/shared/SharedDefines.h').read_text();raid=block(unit,'bool Unit::IsInRaidWith(');router=block(spell,'void Spell::SelectImplicitCasterObjectTargets(')
constants=[]
for name in sorted(set(re.findall(r'\bTARGET_UNIT_[A-Z0-9_]+\b',router))):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
metadata=json.loads((scope/'pact-configured-metadata.json').read_text());assert metadata['targets']==[1,5] and metadata['lesser_targets']==[56,56]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@',''.join(constants)).replace('@RAID@',raid).replace('@ROUTER@',router)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS full native IsInRaidWith: self included even solo, own pet, same raid/allsubgroups, foreign/no-group negatives; full native SelectImplicitCasterObjectTargets actualGreater48093caster1+pet5 selectsowner andcurrentdemon, absentpet/missingtarget guards, no unrelated pet. Lesser56RAID both effects and nativeWorldObjectSpellTargetCheck self/friendly/raid admissions covered byshared group suite. Worldsearch/radius/faction/group backend and aura insertion adapted.')
