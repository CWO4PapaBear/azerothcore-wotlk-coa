from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();chunks=[];start=0
for j in range(2):
 a=s.index('            case 417801:',start);b=s.index('            // Marked for Death',a);chunks.append(s[a:b]);start=b
s=(r/'src/server/coa/Area52Dependencies.inc').read_text();a=s.index('            case 34948:');b=s.index('            case ',s.index('                break;',a));metadata=s[s.index('            case 35098:'):b]
code=r"""#include <cassert>
#include <array>
using uint32=unsigned;using int32=int;
constexpr unsigned EFFECT_2=2,SPELL_EFFECT_APPLY_AURA=6,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELLMOD_COOLDOWN=11,TARGET_UNIT_CASTER=1;
struct flag96:std::array<unsigned,3>{flag96(unsigned a=0,unsigned b=0,unsigned c=0):std::array<unsigned,3>{a,b,c}{}};unsigned SpellImplicitTargetInfo(unsigned n){return n;}
struct Effect{unsigned Effect=0,ApplyAuraName=0,MiscValue=0,DieSides=0,TargetA=0,TargetB=0;int BasePoints=0;flag96 SpellClassMask{};};
struct SpellInfo{unsigned Id;Effect Effects[3];unsigned ProcCharges=0;};void metadata(SpellInfo*info){switch(info->Id){@META@ default:break;}}
struct Unit{bool enabled=true;int health=34;Unit*ToPlayer(){return this;}bool HealthBelowPct(int n){return health<n;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->enabled;}}
struct Aura{int amount;int GetAmount(){return amount;}};void AddPct(float&v,int n){v*=1+n/100.f;}
float magic(unsigned misc,Unit*owner,Unit*victim,Aura*a){float DoneTotalMod=1;auto i=&a;switch(misc){@MAGIC@ default:break;}return DoneTotalMod;}
float weapon(unsigned misc,Unit*owner,Unit*victim,Aura*a){float DoneTotalMod=1;auto i=&a;switch(misc){@WEAPON@ default:break;}return DoneTotalMod;}
int main(){for(unsigned id:{35098u,35099u,835099u}){SpellInfo i{id};metadata(&i);assert(i.ProcCharges==2);metadata(&i);assert(i.ProcCharges==2);}Unit owner,victim;for(unsigned rank=1;rank<=3;++rank){Aura aura{int(rank*4)};for(auto fn:{magic,weapon}){for(int hp:{34,35,36}){victim.health=hp;float expected=hp<35?1+rank*.04f:1;assert(fn(417800+rank,&owner,&victim,&aura)==expected);}owner.enabled=false;victim.health=1;assert(fn(417800+rank,&owner,&victim,&aura)==1);owner.enabled=true;assert(fn(1,&owner,&victim,&aura)==1);}SpellInfo info{rank==1?34948u:rank==2?34949u:834949u};metadata(&info);auto&e=info.Effects[2];assert(e.Effect==6&&e.ApplyAuraName==107&&e.MiscValue==11&&e.BasePoints+1==-int(rank*20000)&&e.SpellClassMask==flag96(32,0,0));metadata(&info);assert(e.BasePoints+1==-int(rank*20000));}}
""".replace('@META@',metadata).replace('@MAGIC@',chunks[0]).replace('@WEAPON@',chunks[1])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS production Rapid Killing both damage paths all ranks, 34/35/36 health boundaries, other mode and unrelated modifiers; native rank cooldown metadata repeated application. Caller eligibility and proc charges tracked separately.')
