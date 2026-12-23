from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();load=block(source,'SpellSpecificType SpellInfo::LoadSpellSpecific(');part=block(load,'        case SPELLFAMILY_WARLOCK:')
native='SpellSpecificType SpellInfo::LoadSpellSpecific()const{switch(SpellFamilyName){'+part+'}return SPELL_SPECIFIC_NORMAL;}\n'+block(source,'SpellSpecificType SpellInfo::GetSpellSpecific(')+'\n'+block(source,'bool SpellInfo::IsAuraExclusiveBySpecificWith(')
enum=block((root/'src/server/game/Spells/SpellInfo.h').read_text(),'enum SpellSpecificType')+';'
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());setup=[]
for row in queue:
 if row['kind']!='ability' or row['id'] not in [2713,2971]:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];assert r[208]==5;setup.append('{SpellInfo info;info.Id='+str(id)+';info.SpellFamilyName='+str(r[208])+';info.Dispel='+str(r[2])+';info.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};info._spellSpecific=info.LoadSpellSpecific();assert(info.GetSpellSpecific()==SPELL_SPECIFIC_WARLOCK_ARMOR);armors.push_back(info);}')
code=r'''#include <array>
#include <cassert>
#include <cstdint>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
@ENUM@
enum{SPELLFAMILY_WARLOCK=5,DISPEL_CURSE=2};
struct SpellInfo{unsigned Id=0,SpellFamilyName=0,Dispel=0;std::array<unsigned,3>SpellFamilyFlags{};SpellSpecificType _spellSpecific=SPELL_SPECIFIC_NORMAL;SpellSpecificType LoadSpellSpecific()const;SpellSpecificType GetSpellSpecific()const;bool IsAuraExclusiveBySpecificWith(SpellInfo const*)const;};
int TrackedResourceType(SpellInfo const*){return 0;}
@FUNCTIONS@
int main(){std::vector<SpellInfo>armors;@SETUP@ assert(armors.size()==14);for(auto const&a:armors)for(auto const&b:armors){assert(a.IsAuraExclusiveBySpecificWith(&b));assert(b.IsAuraExclusiveBySpecificWith(&a));}SpellInfo unrelated;for(auto const&a:armors){assert(!a.IsAuraExclusiveBySpecificWith(&unrelated));assert(!unrelated.IsAuraExclusiveBySpecificWith(&a));}SpellInfo curse;curse.SpellFamilyName=5;curse.Dispel=2;assert(curse.LoadSpellSpecific()==SPELL_SPECIFIC_CURSE);SpellInfo corruption;corruption.SpellFamilyName=5;corruption.SpellFamilyFlags={2,0,0};assert(corruption.LoadSpellSpecific()==SPELL_SPECIFIC_WARLOCK_CORRUPTION);}
'''.replace('@ENUM@',enum).replace('@FUNCTIONS@',native).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native Warlock branch of LoadSpellSpecific ->cached GetSpellSpecific->whole IsAuraExclusiveBySpecificWith all10native DemonSkin/DemonArmor chain+4FelArmor ranks pairwise/reversed; curse/corruption/unrelated negatives. Otherfamilyclassifierbranches excluded and aura application/removal engine consumes this predicate separately; no live aura insertion.')
