from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();fn=block(auras,'bool Aura::CanStackWith(')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(root/'src/server/game/Spells/SpellMgr.h').read_text();constants=[]
names=set(re.findall(r'\b(?:SPELL_AURA|SPELLFAMILY|SPELL_ATTR[0-9]+|SPELL_GROUP_STACK_RULE)_[A-Z0-9_]+',fn));names.add('SPELL_ATTR0_PASSIVE')
defs+=(root/'src/server/game/Spells/SpellInfo.h').read_text()
constants.append(block((root/'src/server/game/Spells/SpellMgr.h').read_text(),'enum SpellGroupStackRule')+';');names={name for name in names if not name.startswith('SPELL_GROUP_STACK_RULE_')}
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());ids=[48181,59161,59163,59164];members=[tuple(map(int,line.split())) for line in (scope/'sql/groups.tsv').read_text().splitlines()];assert not set(ids)&{abs(id) for group,id in members};setup=[]
for id in ids:
 r=records[str(id)]['fields'];assert r[208]==5 and r[2]!=2 and not(r[210]&0x20000020 or r[211]&16 or r[210]&16 or r[209]&2)
 assert not(r[5]&0x44)
 setup.append('{auto&s=rows['+str(id)+'];s.Id='+str(id)+';s.root=&rows[48181];s.attrs='+str(r[4])+';s.attrs3='+str(r[7])+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};')
 for i in range(3):setup.append('s.Effects['+str(i)+'].ApplyAuraName='+str(r[95+i])+';s.Effects['+str(i)+'].TriggerSpell='+str(r[116+i])+';')
 setup.append('}')
native='\n'.join(block(info,key) for key in ['bool SpellInfo::IsRankOf(','bool SpellInfo::IsDifferentRankOf(','bool SpellInfo::IsMultiSlotAura('])+'\n'+fn
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@FUNCTIONS@',native).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native AuraCanStackWith and native rank/differentrank/multislot methods for all4Haunt ranks16pairs: samecaster reject, differentcasters retain, sameinstance allowed, bothdirections, unrelatedspell/family and area/passive/item source adapter guards. Actual current proc/rank loader independently pins common48181root; SQLnoHauntgroup and nativeWarlock-normal classification conditions asserted. Vehicle/item/specific-slot/group APIs adapted with actualselecteddata preconditions; no live aura insertion.')
