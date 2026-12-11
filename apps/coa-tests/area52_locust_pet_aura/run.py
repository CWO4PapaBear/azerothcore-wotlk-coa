import os
from pathlib import Path
import subprocess,tempfile
r=Path(os.environ.get('AREA52_LOCUST_SURVIVAL_SOURCE_ROOT',Path(__file__).resolve().parents[3]))
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();fn=block(s,'void Unit::AddPetAura(')+'\n'+block(s,'void Unit::RemovePetAura(')
code=r"""#include <cassert>
#include <set>
struct PetAura{unsigned aura;unsigned GetAura(unsigned)const{return aura;}};struct Unit;using Pet=Unit;
struct Unit{bool player=true;Unit*pet=nullptr,*charm=nullptr;std::set<PetAura const*>m_petAuras;std::set<unsigned>auras;bool IsPlayer(){return player;}Unit*ToPlayer(){return this;}Unit*GetPet(){return pet;}Unit*GetCharm(){return charm;}void CastPetAura(PetAura const*p){auras.insert(p->aura);}void RemoveAurasDueToSpell(unsigned id){auras.erase(id);}void AddPetAura(PetAura const*);void RemovePetAura(PetAura const*);};
namespace AscensionFreePick{bool Applies(Unit*){return true;}}unsigned Area52PetAuraId(Unit*,PetAura const*p){return p->aura;}
@FN@
int main(){for(unsigned id:{75593u,75446u,75447u}){Unit owner,pet,charm;PetAura entry{id};owner.AddPetAura(&entry);assert(owner.m_petAuras.contains(&entry)&&owner.auras.empty());owner.pet=&pet;owner.AddPetAura(&entry);assert(pet.auras.contains(id)&&owner.m_petAuras.size()==1);owner.charm=&charm;charm.auras.insert(id);owner.RemovePetAura(&entry);assert(owner.m_petAuras.empty()&&pet.auras.empty()&&charm.auras.empty());owner.pet=nullptr;owner.AddPetAura(&entry);assert(charm.auras.contains(id));owner.RemovePetAura(&entry);assert(charm.auras.empty());owner.player=false;owner.AddPetAura(&entry);assert(owner.m_petAuras.empty());}}
""".replace('@FN@',fn)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native FerociousInspiration pet aura grant/removal/pendingwithoutpet/charmfallback/repeatedapplication allthreeSQLhelperids. Tooltip omits actualpetorigin, ownerdecisionpending. Raidarea/stackgroups separately traced.')
