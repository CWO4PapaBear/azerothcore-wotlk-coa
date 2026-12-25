from pathlib import Path
import runpy,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
for name in ['periods.py','cooldowns.py']:runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')
s=(root/'src/server/coa/AscensionHeroPriest.cpp').read_text();a=s.index('class aura_hero_priest_reach_capstone :');s=s[a:];a=s.index('bool CheckProc(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=r"""
#include <cassert>
constexpr float REACH_CAPSTONE_YARDS=20;
struct Unit{float distance=0;bool IsWithinDist(Unit*t,float range){return t->distance<=range;}};
struct ProcEventInfo{Unit*target;Unit*GetProcTarget(){return target;}};
struct Script{Unit*owner;Unit*GetTarget(){return owner;}@CHECK@};
int main(){Unit owner,target;Script script{&owner};ProcEventInfo event{&target};for(float d:{0.f,19.99f,20.f,20.01f,40.f}){target.distance=d;assert(script.CheckProc(event)==(d>20));}event.target=nullptr;assert(!script.CheckProc(event));event.target=&owner;owner.distance=50;assert(!script.CheckProc(event));}
""".replace('@CHECK@',s[a:b]).replace('#include <cassert>','#include <cassert>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual Holy Reach distance script strict20yard boundary, null/self controls; native distance primitive adapted. Direct-event/type/chance capture separate from payload/cadence.')
