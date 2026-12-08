from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent
r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())
s=(ROOT/'src/server/coa/AscensionPerforatingShots.cpp').read_text()
start=s.index('    void CalculateReduction(');end=s.index('    void HandleApply(',start)
method=s[start:end]
stub=r'''
#include <cassert>
#include <cstdint>
#include <map>
using uint32=uint32_t;using int32=int32_t;
enum{EFFECT_0,EFFECT_1};
enum{SPELL_PIERCING_SHOTS_R1=53234,SPELL_PIERCING_SHOTS_R2=53237,SPELL_PIERCING_SHOTS_R3=53238};
struct Unit;
struct Effect{int32 base=0;int32 CalcValue(Unit*)const{return base+1;}};
struct Info{Effect Effects[3];};
struct AuraEffect{Info info;Info const* GetSpellInfo()const{return &info;}};
struct Unit{bool player=true,area=true;std::map<uint32,AuraEffect> ranks;Unit* ToPlayer(){return player?this:nullptr;}AuraEffect const* GetAuraEffect(uint32 id,int){auto it=ranks.find(id);return it==ranks.end()?nullptr:&it->second;}};
namespace AscensionFreePick{bool Applies(Unit* p){return p->area;}}
struct Harness{Unit* caster;Unit* GetCaster(){return caster;}
'''
cases=[]
for sid in (53234,53237,53238):
 d=r[str(sid)];assert d['EffectDieSides[1]']==1 and d['EffectRealPointsPerLevel[1]']==0
 bp=d['EffectBasePoints[1]'];expected=bp+1
 cases.append('{Unit u;u.ranks['+str(sid)+'].info.Effects[1].base='+str(bp)+';Harness h{&u};int32 amount=0;bool recalc=true;h.CalculateReduction(nullptr,amount,recalc);assert(amount=='+str(expected)+'&&!recalc);}')
assert all(r['63468'][f'EffectBasePoints[{i}]']+r['63468'][f'EffectDieSides[{i}]']==0 for i in (1,2))
cases.append('{Unit u;Harness h{&u};int32 a=7;bool b=true;h.CalculateReduction(nullptr,a,b);assert(a==0&&!b);u.area=false;a=7;b=true;h.CalculateReduction(nullptr,a,b);assert(a==7&&b);h.caster=nullptr;h.CalculateReduction(nullptr,a,b);assert(a==7&&b);}')
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+method+'};int main(){'+''.join(cases)+'}')
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS actual Piercing Shots reduction handler: baseline zero modifiers, rank 5/10/15% reductions, missing talent/caster and other-realm isolation. CalcValue adapter covers the captured constant rank fields; full native registration/build and final absorb/heal path remain separate gates.')
