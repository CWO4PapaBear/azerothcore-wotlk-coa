from pathlib import Path
import json,subprocess,tempfile
r=Path(__file__).resolve().parents[3];here=Path(__file__).parent
s=(r/'src/server/game/Spells/SpellInfo.cpp').read_text();a=s.index('bool SpellInfo::IsAffected(');b=s.index('uint8 SpellInfo::CalcMaxAuraStacks',a);native=s[a:b]
s=(r/'src/server/coa/Area52Dependencies.inc').read_text();a=s.index('            case 30289:');b=s.index('            case 33589:',a);metadata=s[a:b]
rows=json.loads((here/'records.json').read_text());cases=json.loads((here/'cases.json').read_text());tests=[]
for source,effect,target in cases:
 a=rows[str(source)]['record'];b=rows[str(target)]['record'];m=a[122+effect*3:125+effect*3]
 tests.append('{SpellInfo parent{'+str(source)+','+str(a[208])+',{}},target{'+str(target)+','+str(b[208])+',{'+','.join(map(str,b[209:212]))+'}};parent.Effects['+str(effect)+'].SpellClassMask={'+','.join(map(str,m))+'};metadata(&parent);assert(target.IsAffected(parent.SpellFamilyName,parent.Effects['+str(effect)+'].SpellClassMask));target.SpellFamilyName=3;assert(!target.IsAffected(parent.SpellFamilyName,parent.Effects['+str(effect)+'].SpellClassMask));}')
code=r'''#include <cassert>
#include <array>
using uint32=unsigned;constexpr unsigned EFFECT_0=0;
struct flag96{std::array<unsigned,3>v{};flag96()=default;flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}operator bool()const{return v[0]||v[1]||v[2];}unsigned&operator[](unsigned i){return v[i];}friend bool operator&(flag96 const&a,flag96 const&b){return(a.v[0]&b.v[0])||(a.v[1]&b.v[1])||(a.v[2]&b.v[2]);}};
struct Effect{flag96 SpellClassMask;};struct SpellInfo{unsigned Id,SpellFamilyName;flag96 SpellFamilyFlags;Effect Effects[3];bool IsAffected(unsigned,flag96 const&)const;};
@NATIVE@
void metadata(SpellInfo*info){switch(info->Id){@METADATA@default:break;}}
int main(){@TESTS@ SpellInfo hand{954611,5,{0,0,256}};assert(!hand.IsAffected(5,flag96(129,200896,2)));assert(hand.IsAffected(5,flag96(129,200896,258)));}
'''.replace('@NATIVE@',native).replace('@METADATA@',metadata).replace('@TESTS@',''.join(tests))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
affect=json.loads((here/'spell-affect.json').read_text())['rows']
for source in [18427,18428,18429,61330,61331]:assert set(range(760082,760090))<={x[2] for x in affect if x[1]==source}
print('PASS '+str(len(cases))+' native rank/target family-mask positives and wrongfamily negatives; rank2HandGuldan failingraw/correctedmask; all5Aggression namedtargetrecords. Fullreplacementdispatcher remains integrationgate.')
