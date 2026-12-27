from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
code=r'''
#include <cassert>
using uint32=unsigned;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,EFFECT_2=2;
struct Unit{bool player=true,area=true,owned=false;Unit const*ToPlayer()const{return player?this:nullptr;}bool IsCharmedOwnedByPlayerOrPlayer()const{return player||owned;}};
struct AuraEffect{unsigned id=22842,index=0,misc=0;unsigned GetId()const{return id;}unsigned GetEffIndex()const{return index;}unsigned GetMiscValueB()const{return misc;}};
namespace AscensionFreePick{bool Applies(Unit const*u){return u&&u->area;}}
namespace Area52Bulwark{bool InsightEffect(unsigned i,bool p){return i==(p?1u:0u);}}
@PVP@
@TAKEN@
int main(){Unit defender,npc,player,pet;npc.player=false;pet.player=false;pet.owned=true;AuraEffect a;for(auto*attacker:{&npc,&player,&pet})for(unsigned slot:{0u,2u}){a.index=slot;assert(IsAscensionTuningDamageTakenSource(&a,attacker,&defender)==(slot==(attacker->IsCharmedOwnedByPlayerOrPlayer()?2u:0u)));}a.index=0;assert(IsAscensionTuningDamageTakenSource(&a,nullptr,&defender));a.index=2;assert(!IsAscensionTuningDamageTakenSource(&a,nullptr,&defender));defender.area=false;for(unsigned slot:{0u,2u}){a.index=slot;assert(IsAscensionTuningDamageTakenSource(&a,&npc,&defender));assert(IsAscensionTuningDamageTakenSource(&a,&player,&defender));}defender.area=true;a.id=871;for(unsigned slot:{0u,1u}){a.index=slot;assert(IsAscensionTuningDamageTakenSource(&a,&npc,&defender)==(slot==0));assert(IsAscensionTuningDamageTakenSource(&a,&player,&defender)==(slot==1));}a.id=498;for(unsigned slot:{0u,1u,2u}){a.index=slot;assert(IsAscensionTuningDamageTakenSource(&a,&npc,&defender));assert(IsAscensionTuningDamageTakenSource(&a,&player,&defender));}}
'''.replace('@PVP@',block(s,'static bool IsAscensionPvpTuningAura(')).replace('@TAKEN@',block(s,'static bool IsAscensionTuningDamageTakenSource(')).replace('#include <cassert>','#include <cassert>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual IsAscensionTuningDamageTakenSource Frenzied selected mitigation slot0PvE/slot2PvP; owned pet and null attacker; stockrealm/unrelated/ShieldWall sibling preserved. Full damage calculation, absorb and deferred heal remain separate.')
