from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text();b=(root/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text()
a=a[a.index('class spell_ascension_roll_the_bones'):];b=b[b.index('class spell_area52_roll_the_bones'):]
code=r"""
#include <cassert>
#include <array>
#include <set>
#include <vector>
#include "AscensionWhiteWalkerSupportRules.h"
using uint32=unsigned;using SpellEffIndex=unsigned;
constexpr unsigned TRIGGERED_FULL_MASK=1;
namespace AscensionFreePick{bool active=false;bool Enabled(){return active;}}
unsigned roll=0;unsigned urand(unsigned,unsigned){return roll;}
namespace Acore::Containers{template<class T>unsigned SelectRandomContainerElement(T const&t){return t[roll];}}
constexpr std::array<unsigned,8> ROLL_THE_BONES_ENHANCEMENTS={760082,760083,760084,760085,760086,760087,760088,760089};
struct Unit{std::set<std::pair<unsigned,unsigned>> auras;unsigned casts=0;unsigned GetGUID(){return 1;}void RemoveAurasDueToSpell(unsigned s,unsigned owner){auras.erase({s,owner});}void CastSpell(Unit*,unsigned s,unsigned){auras.insert({s,1});++casts;}};
struct Base{Unit* caster;Unit*GetCaster(){return caster;}void PreventHitDefaultEffect(unsigned){}};
struct Generic:Base{@LOADA@ @BODYA@};struct Area:Base{@LOADB@ @BODYB@};
int main(){
for(bool active:{false,true})for(unsigned order=0;order<2;++order)for(unsigned choice=0;choice<8;++choice){
AscensionFreePick::active=active;roll=choice;Unit u;u.auras={{760082,1},{760083,1},{760082,2},{999,1}};Generic g;Area a;g.caster=&u;a.caster=&u;
for(unsigned cycle=0;cycle<3;++cycle){if(order){if(g.Load())g.RollEnhancement(1);if(a.Load())a.Enhance(1);}else{if(a.Load())a.Enhance(1);if(g.Load())g.RollEnhancement(1);}assert(u.casts==cycle+1);assert(u.auras.contains({760082,2})&&u.auras.contains({999,1}));unsigned owned=0;for(auto [s,o]:u.auras)if(o==1&&s>=760082&&s<=760089)++owned;assert(owned==1);assert(u.auras.contains({760082+choice,1}));}
}}
"""
for token,value in [('LOADA',method(a,'bool Load()')),('LOADB',method(b,'bool Load()')),('BODYA',method(a,'void RollEnhancement(')),('BODYB',method(b,'void Enhance('))]:code=code.replace('@'+token+'@',value.replace(' override',''))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS production Load/callbacks: exactly one cast across both script orders, all eight Area52/eight other-realm outcomes, repeated rolls, caster ownership and unrelated aura preservation. Native dispatcher inspected separately; random helper deterministically controlled. Pool design remains separately recorded.')
