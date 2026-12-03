from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/scripts/Spells/spell_hunter.cpp').read_text();s=s[s.index('class spell_hun_aspect_of_the_beast'):]
def method(sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
code=r"""
#include <cassert>
using uint32=unsigned;using AuraEffectHandleModes=int;struct AuraEffect{};constexpr unsigned SPELL_HUNTER_ASPECT_OF_THE_BEAST=13161,SPELL_HUNTER_ASPECT_OF_THE_BEAST_PET=61669;
struct Unit{bool player=true,aura=true;Unit*owner=nullptr,*pet=nullptr;unsigned cast=0,removed=0;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}Unit*GetPet(){return pet;}Unit*GetOwner(){return owner;}bool HasAura(unsigned id){assert(id==13161);return aura;}void CastSpell(Unit*,unsigned id,bool){cast=id;}void RemoveAurasDueToSpell(unsigned id){removed=id;}};using Player=Unit;using Pet=Unit;
struct Manager{unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}}manager;auto sSpellMgr=&manager;
struct Script{Unit*caster=nullptr,*owner=nullptr;unsigned id=13161;int duration=100;Unit*GetCaster(){return caster;}Unit*GetUnitOwner(){return owner;}unsigned GetId(){return id;}void SetDuration(int n){duration=n;}METHODS};
int main(){Script s;Unit p,pet;s.caster=&p;s.owner=&pet;pet.owner=&p;p.pet=&pet;s.OnApply(nullptr,0);assert(p.cast==61669);s.OnRemove(nullptr,0);assert(pet.removed==61669);s.id=61669;s.OnPetApply(nullptr,0);assert(s.duration==100);p.aura=false;s.OnPetApply(nullptr,0);assert(s.duration==0);s.duration=100;pet.owner=nullptr;s.OnPetApply(nullptr,0);assert(s.duration==0);p.pet=nullptr;p.cast=0;s.OnApply(nullptr,0);assert(p.cast==0);s.caster=nullptr;s.OnRemove(nullptr,0);s.OnApply(nullptr,0);}
""".replace('METHODS','\n'.join(method(n) for n in ['void OnApply(','void OnRemove(','void OnPetApply(']))
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS actual Aspect pet grant/remove and owner-aura validation; absent caster/pet and stale owner rejected; spell-twin lookup API adapter keeps canonical IDs. Native AP/untrackable consumers qualified separately.')
