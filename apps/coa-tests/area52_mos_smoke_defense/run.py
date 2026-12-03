from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text();s=s[s.index('class spell_area52_smoke_bomb_defense'):]
code=r"""
#include <cassert>
#include <initializer_list>
constexpr unsigned TRIGGERED_FULL_MASK=1;
struct Unit{bool player=true,active=true;unsigned casts=0;Unit*ToPlayer(){return player?this:nullptr;}void CastSpell(Unit*target,unsigned id,unsigned mask){assert(target==this&&id==954533&&mask==1);++casts;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}
struct Probe{Unit*unit;Unit*GetCaster(){return unit;}@LOAD@ @DEFEND@};
int main(){for(bool active:{false,true})for(bool player:{false,true}){Unit u;u.active=active;u.player=player;Probe p{&u};if(p.Load())p.Defend();assert(u.casts==unsigned(active&&player));}}
""".replace('@LOAD@',method(s,'bool Load()').replace(' override','')).replace('@DEFEND@',method(s,'void Defend()'))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native SmokeBomb successful-cast defense grant, caster identity, player/realm exclusions. Boundary targeting intentionally remains a recorded design/implementation gap; generic native damage percent aura87 unchanged.')
