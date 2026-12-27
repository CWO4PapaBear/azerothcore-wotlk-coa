from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();p=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text()
native=block(p,'void Pet::CastPetAuras(')+'\n'+block(u,'void Unit::CastPetAura(')
code=r'''
#include <cassert>
#include <set>
#include <vector>
using uint32=unsigned;using int32=int;
struct PetAura{unsigned id=886395;bool remove=false;bool IsRemovedOnChangePet()const{return remove;}int GetDamage()const{return 15;}};
using PetAuraSet=std::set<PetAura const*>;
struct Unit{bool player=true;PetAuraSet m_petAuras;std::vector<unsigned> events;bool IsPlayer(){return player;}Unit*ToPlayer(){return this;}void RemovePetAura(PetAura const*a){m_petAuras.erase(a);events.push_back(0);}void CastPetAura(PetAura const*);void CastSpell(Unit*,unsigned id,bool){events.push_back(id);}void CastCustomSpell(Unit*,unsigned id,int*,void*,void*,bool){events.push_back(id);}};
struct Pet:Unit{Unit*owner=nullptr;bool permanent=true;Unit*GetOwner(){return owner;}bool IsPermanentPetFor(Unit*){return permanent;}void CastPetAuras(bool);};
unsigned Area52PetAuraId(Unit*,PetAura const*a){return a->id;}
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}} manager;auto*sSpellMgr=&manager;
@NATIVE@
int main(){PetAura aura;Unit owner;owner.m_petAuras.insert(&aura);Pet first;first.owner=&owner;first.CastPetAuras(true);assert(first.events==std::vector<unsigned>{886395});Pet replacement;replacement.owner=&owner;replacement.CastPetAuras(false);assert(replacement.events==first.events);owner.m_petAuras.clear();Pet expired;expired.owner=&owner;expired.CastPetAuras(false);assert(expired.events.empty());Pet orphan;orphan.CastPetAuras(true);assert(orphan.events.empty());owner.m_petAuras.insert(&aura);Pet temporary;temporary.owner=&owner;temporary.permanent=false;temporary.CastPetAuras(true);assert(temporary.events.empty());owner.player=false;first.events.clear();first.CastPetAuras(true);assert(first.events.empty());owner.player=true;aura.remove=true;replacement.events.clear();replacement.CastPetAuras(false);assert(replacement.events.empty()&&owner.m_petAuras.empty()&&owner.events.back()==0);Unit charm;charm.CastPetAura(&aura);assert(charm.events==std::vector<unsigned>{886395});}
'''.replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 f=Path(d);(f/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(f/'test.cpp'),'-o',str(f/'test')],check=True);subprocess.run([str(f/'test')],check=True)
print('PASS whole native CastPetAuras/CastPetAura with observed cast/removal events: replacement, expired owner registration, no owner, nonplayer owner, temporary pet, remove-on-change and direct charm cast. Spell dispatch adapted; duration covered by separate native CalcSpellDuration fixture.')
