from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
s=(r/'src/server/coa/Area52Dependencies.inc').read_text();a=s.index('            case 53241:');b=s.index('            case 35098:',a);metadata=s[a:b]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();blocks=[];start=0
for i in range(2):
 a=s.index('            case 7598:',start);b=s.index('            // Dirty Deeds',a);blocks.append(s[a:b]);start=b
s=(r/'src/server/game/Spells/SpellInfo.cpp').read_text();affected='bool IsAffected('+s.split('bool SpellInfo::IsAffected(',1)[1].split('\nuint8 SpellInfo::CalcMaxAuraStacks',1)[0]
code=r"""#include <cassert>
#include <array>
using uint32=unsigned;constexpr unsigned EFFECT_0=0,SPELL_AURA_MOD_STALKED=151,SPELLFAMILY_HUNTER=9;
struct flag96{std::array<unsigned,3>v;flag96(unsigned a=0,unsigned b=0,unsigned c=0):v{a,b,c}{}unsigned&operator[](int i){return v[i];}explicit operator bool()const{return v[0]||v[1]||v[2];}flag96 operator&(flag96 const&o)const{return {v[0]&o.v[0],v[1]&o.v[1],v[2]&o.v[2]};}};
struct Effect{flag96 SpellClassMask{399361,276955137,1};};struct SpellInfo{unsigned Id=0,SpellFamilyName=9;flag96 SpellFamilyFlags;Effect Effects[3];@AFFECTED@};void metadata(SpellInfo*info){switch(info->Id){@META@ default:break;}}
struct Victim{bool marked=false;bool GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned){return marked;}};struct AuraEffect{int amount;int GetAmount(){return amount;}};void AddPct(float&v,int a){v*=1+a/100.f;}
float magic(unsigned misc,Victim*victim,AuraEffect*a){float DoneTotalMod=1;auto i=&a;switch(misc){@MAGIC@ default:break;}return DoneTotalMod;}
float weapon(unsigned misc,Victim*victim,AuraEffect*a){float DoneTotalMod=1;auto i=&a;switch(misc){@WEAPON@ default:break;}return DoneTotalMod;}
int main(){unsigned rank=0;for(unsigned id:{53241u,53243u,53244u,53245u,53246u}){++rank;SpellInfo aura;aura.Id=id;SpellInfo frenzy;frenzy.Id=954587;frenzy.SpellFamilyFlags={0,0,4194304};assert(!frenzy.IsAffected(9,aura.Effects[0].SpellClassMask));metadata(&aura);assert(frenzy.IsAffected(9,aura.Effects[0].SpellClassMask));frenzy.SpellFamilyName=8;assert(!frenzy.IsAffected(9,aura.Effects[0].SpellClassMask));metadata(&aura);assert(aura.Effects[0].SpellClassMask[2]==4194305);Victim victim;AuraEffect effect{int(rank)};for(auto fn:{magic,weapon}){assert(fn(std::array<unsigned,5>{7602,7602,7600,7599,7598}[rank-1],&victim,&effect)==1);victim.marked=true;assert(fn(std::array<unsigned,5>{7602,7602,7600,7599,7598}[rank-1],&victim,&effect)==1+rank/100.f);victim.marked=false;assert(fn(999,&victim,&effect)==1);}}}
""".replace('@META@',metadata).replace('@AFFECTED@',affected).replace('@MAGIC@',blocks[0]).replace('@WEAPON@',blocks[1])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native MarkedForDeath five ranks, correctedFrenzyfamilymatch/foreignfamilyrejection, bothactualdamagebranches requireHunterMark, unrelatedmodifier and repeatmetadata. Basecorrection overwrite represented explicitly; hit/crit scheduling separately tested.')
