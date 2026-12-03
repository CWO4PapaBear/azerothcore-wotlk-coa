from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/scripts/Spells/spell_druid.cpp').read_text();part=source[source.index('class spell_dru_starfall_dummy'):];filter=extract(part,'void FilterTargets(');dummy=extract(part,'void HandleDummy(');splash=extract(source[source.index('class spell_dru_starfall_aoe'):],'void FilterTargets(')
 d=json.loads((Path(__file__).parent/'starfall-records.json').read_text());parent=d['48505'];assert parent['duration'][1]==8000 and parent['record'][98]==1000 and parent['record'][116]==50286 and parent['record'][9]==0
 assert d['50286']['record'][80]+1==50288 and d['50288']['record'][117]==50294
 code=r'''
#include <cassert>
#include <list>
#include <vector>
using uint32=unsigned;using SpellEffIndex=unsigned;constexpr unsigned CREATURE_TYPE_BEAST=1,UNIT_STATE_CONTROLLED=1;
struct WorldObject{float x=0;float GetPositionX()const{return x;}float GetPositionY()const{return 0;}float GetPositionZ()const{return 0;}};
struct Unit:WorldObject{unsigned type=0;bool mounted=false,controlled=false;unsigned casts=0,removed=0;bool IsWithinLOS(float x,float,float){return x>=0;}unsigned GetCreatureType(){return type;}bool IsMounted(){return mounted;}bool HasUnitState(unsigned){return controlled;}void RemoveAurasDueToSpell(unsigned id){assert(id==48505);++removed;}void CastSpell(Unit*,unsigned id,bool triggered){assert(id==50288&&triggered);++casts;}};
struct SpellInfo{unsigned Id=48505;};namespace Acore::Containers{template<class T>void RandomResize(T&v,unsigned n){while(v.size()>n)v.pop_back();}}
struct Probe{Unit caster,target;SpellInfo info;bool trigger=true;Unit*GetCaster(){return &caster;}Unit*GetHitUnit(){return &target;}SpellInfo const*GetTriggeringSpell(){return trigger?&info:nullptr;}unsigned GetEffectValue(){return 50288;}@FILTER@ @DUMMY@};
struct Splash{WorldObject*primary;WorldObject*GetExplTargetUnit(){return primary;}@SPLASH@};
int main(){Probe p;WorldObject a,b,c,blocked;blocked.x=-1;std::list<WorldObject*>targets{&blocked,&a,&b,&c};p.FilterTargets(targets);assert(targets.size()==2);for(auto x:targets)assert(x!=&blocked);
for(unsigned tick=0;tick<8;++tick){std::list<WorldObject*>ts{&a,&b,&c};p.FilterTargets(ts);for(auto x:ts){(void)x;p.HandleDummy(0);}}assert(p.caster.casts==16);
p.caster.controlled=true;p.HandleDummy(0);assert(p.caster.casts==16&&p.caster.removed==0);p.caster.controlled=false;p.HandleDummy(0);assert(p.caster.casts==17);
p.caster.mounted=true;p.HandleDummy(0);assert(p.caster.removed==1&&p.caster.casts==17);p.caster.mounted=false;p.caster.type=1;p.HandleDummy(0);assert(p.caster.removed==2&&p.caster.casts==17);p.trigger=false;p.HandleDummy(0);assert(p.caster.removed==2);p.caster.type=0;
std::list<WorldObject*>single{&a};p.FilterTargets(single);assert(single.size()==1);std::list<WorldObject*>empty;p.FilterTargets(empty);assert(empty.empty());Splash splash{&a};std::list<WorldObject*>neighbors{&a,&b,&c};splash.FilterTargets(neighbors);assert(neighbors.size()==2);for(auto x:neighbors)assert(x!=&a);
}
'''.replace('@FILTER@',filter).replace('@DUMMY@',dummy).replace('@SPLASH@',splash)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native Starfall selection/dummy/splash handlers: LOS,2-per-pulse,8data-derived pulses=>16max, sparse/empty targets, beast/mount cancellation, control suppression/resume, splash excludes primary. Random selection adapter deterministic; full aura timer scheduling and radius/hostility map selection separate.')
if __name__=='__main__':main()
