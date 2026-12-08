from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
check=block((r/'src/server/coa/AscensionSavageCombat.cpp').read_text(),'bool Check(');s=(r/'src/server/scripts/Spells/spell_rogue.cpp').read_text();s=s[s.index('class spell_rog_savage_combat'):];update=block(s,'void Update(')
code=r"""#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;constexpr unsigned DISPEL_POISON=4;struct AuraEffect{};struct SpellInfo{unsigned Dispel=4;};struct Aura{unsigned caster=1;SpellInfo info;unsigned GetCasterGUID(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}};struct App{Aura*a;Aura*GetBase(){return a;}};
struct Unit{bool enabled=true;unsigned guid=1;std::set<unsigned>ranks;using AuraApplicationMap=std::map<unsigned,App*>;AuraApplicationMap auras;Unit*ToPlayer(){return this;}unsigned GetGUID(){return guid;}auto const&GetAppliedAuras(){return auras;}bool HasAura(unsigned id){return ranks.contains(id);}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->enabled;}}
struct ProcEventInfo{Unit*actor,*target;SpellInfo*info;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}SpellInfo const*GetSpellInfo(){return info;}};
struct Check{Unit*owner;Unit*GetUnitOwner(){return owner;}@CHECK@};
struct Debuff{Unit*owner,*caster;unsigned id=58684;int duration=10000;Unit*GetUnitOwner(){return owner;}Unit*GetCaster(){return caster;}unsigned GetCasterGUID(){return caster?caster->guid:0;}unsigned GetId(){return id;}void SetDuration(int n){duration=n;}@UPDATE@};
int main(){Unit owner,target,other;other.guid=2;SpellInfo poison;Aura aura;App app{&aura};target.auras[1]=&app;ProcEventInfo e{&owner,&target,&poison};Check c{&owner};assert(c.Check(e));e.actor=&other;assert(!c.Check(e));e.actor=&owner;aura.caster=2;assert(!c.Check(e));aura.caster=1;poison.Dispel=0;assert(!c.Check(e));poison.Dispel=4;e.info=nullptr;assert(!c.Check(e));e.info=&poison;e.target=nullptr;assert(!c.Check(e));owner.enabled=false;assert(c.Check(e));owner.enabled=true;e.target=&target;for(unsigned rank:{51682u,58413u}){owner.ranks={rank};Debuff d{&target,&owner,rank==51682?58684u:58683u};d.Update(nullptr);assert(d.duration==10000);aura.caster=2;d.Update(nullptr);assert(!d.duration);aura.caster=1;d.duration=10000;owner.ranks.clear();d.Update(nullptr);assert(!d.duration);}owner.ranks={51682,58413};Debuff low{&target,&owner,58684};low.Update(nullptr);assert(!low.duration);}
""".replace('@CHECK@',check.replace('bool Check(','bool Eligible(')).replace('@UPDATE@',update).replace('c.Check(e)','c.Eligible(e)')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native SavageCombat ownedpoison/admission/tworanks cleanup, wrongactor/caster/spell/null, upgrade stale-lowerrank removal andothermode. One-second nativeperiodic scheduler and groupstack arbitration separately traced.')
