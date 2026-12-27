from pathlib import Path
import os,json,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();radius=block(s,'float SpellEffectInfo::CalcRadius(');s=(root/'src/server/coa/AscensionHeroPriest.cpp').read_text();check=block(block(s,'class aura_hero_priest_reach_capstone :'),'bool CheckProc(')
r=json.loads((scope/'dependency-records.json').read_text());assert r['827790']['fields'][35]>0 and r['827790']['fields'][118]==827791 and r['827791']['fields'][86]==1
raw=(scope/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);radii={struct.unpack_from('<I',raw,20+i*z)[0]:struct.unpack_from('<3f',raw,24+i*z) for i in range(n)};cases=[]
for id in [596,15237,23455]:
 lo,per,hi=radii[r[str(id)]['fields'][92]]
 for amount in [7,14,20]:cases.append('{Radius value{'+','.join(repr(float(x))+'f' for x in [lo,per,hi])+'};SpellEffectInfo e{&value,&info};caster.pct='+str(amount)+';assert(std::abs(e.CalcRadius(&caster,nullptr)-std::min(value.RadiusMin+value.RadiusPerLevel*caster.level,value.RadiusMax)*(1+'+str(amount)+'/100.f))<.0001f);assert(e.CalcRadius(nullptr,nullptr)==value.RadiusMin);}')
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
constexpr unsigned SPELLMOD_RADIUS=6;constexpr float REACH_CAPSTONE_YARDS=20;
struct Spell{};struct Unit{unsigned level=80,pct=0;float distance=21;unsigned GetLevel(){return level;}Unit*GetSpellModOwner(){return this;}void ApplySpellMod(unsigned,unsigned op,float&v,Spell*){assert(op==6);v*=1+pct/100.f;}bool IsWithinDist(Unit*t,float n){return t->distance<=n;}};using Player=Unit;
struct Info{unsigned Id=596;};struct Radius{float RadiusMin,RadiusPerLevel,RadiusMax;};
struct SpellEffectInfo{Radius*RadiusEntry;Info*_spellInfo;bool HasRadius()const{return RadiusEntry;}float CalcRadius(Unit*,Spell*)const;};
@RADIUS@
struct ProcEventInfo{Unit*target;Unit*GetProcTarget(){return target;}};
struct Reach{Unit*owner;Unit*GetTarget(){return owner;}@CHECK@};
int main(){Unit caster,target;Info info;@CASES@ SpellEffectInfo noRadius{nullptr,&info};assert(noRadius.CalcRadius(&caster,nullptr)==0);Reach reach{&caster};ProcEventInfo event{&target};for(float dist:{0.f,19.999f,20.f,20.001f,100.f}){target.distance=dist;assert(reach.CheckProc(event)==(dist>20));}event.target=&caster;assert(!reach.CheckProc(event));event.target=nullptr;assert(!reach.CheckProc(event));}
""".replace('@RADIUS@',radius).replace('@CHECK@',check).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS full native CalcRadius current Prayer/Nova radius rows plus HolyReach7/14/20%modifier consumer and native capstone distance>20 boundary/self/null controls; native event flags/chance/CD and energize cadence separate.')
