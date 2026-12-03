from pathlib import Path
import subprocess,tempfile,json,os
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/scripts/Spells/spell_warlock.cpp').read_text();a=s.index('class spell_area52_molten_core_dispel');piece=s[a:s.index('// -30108',a)];handler=block(piece,'void HandleDispel(')
assert 'AfterDispel += AuraDispelFn(spell_area52_molten_core_dispel::HandleDispel)' in piece
assert 'RegisterSpellScript(spell_area52_molten_core_dispel)' in s
code=r'''#include <algorithm>
#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;using uint8=unsigned char;struct DispelInfo{};
struct Aura{unsigned charges=0;unsigned GetCharges(){return charges;}void SetCharges(unsigned n){charges=n;}};
struct Unit{bool area=true,alive=true;std::set<unsigned>ranks;std::map<unsigned,Aura>buffs;unsigned casts=0;Unit*ToPlayer(){return this;}bool IsAlive(){return alive;}bool HasAura(unsigned id){return ranks.contains(id);}unsigned GetGUID(){return 1;}Aura*GetAura(unsigned id,unsigned){auto i=buffs.find(id);return i==buffs.end()?nullptr:&i->second;}void CastSpell(Unit*to,unsigned id,bool){assert(to==this);buffs[id].charges=3;++casts;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
bool roll=true;unsigned rolls=0;bool roll_chance_i(unsigned chance){assert(chance==50);++rolls;return roll;}
struct Probe{Unit*caster;Unit*GetCaster(){return caster;}@HANDLER@};
int main(){for(unsigned rank:{47245u,47246u}){Unit u;u.ranks={rank};Probe p{&u};unsigned helper=rank==47245?71162:71165;for(unsigned charges=0;charges<=3;++charges){u.buffs.clear();if(charges)u.buffs[helper].charges=charges;p.HandleDispel(nullptr);assert(u.buffs.at(helper).charges==std::min(3u,charges+1));}u.buffs.clear();roll=false;p.HandleDispel(nullptr);assert(u.buffs.contains(helper)==(rank==47246));roll=true;}Unit u;Probe p{&u};p.HandleDispel(nullptr);assert(!u.casts);u.ranks={47245,47246};p.HandleDispel(nullptr);assert(u.buffs.contains(71165)&&!u.buffs.contains(71162));auto before=u.casts;u.area=false;p.HandleDispel(nullptr);u.area=true;u.alive=false;p.HandleDispel(nullptr);p.caster=nullptr;p.HandleDispel(nullptr);assert(u.casts==before);}
'''.replace('@HANDLER@',handler)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Molten Core dispel rank50/100 percent, one-charge increment0..3 cap3, no-owner/dead/other-mode/no-rank. SQL tested by separate explicit disposable fixture selection area52_mos_molten_sql.')
