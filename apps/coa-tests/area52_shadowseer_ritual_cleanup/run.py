
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Entities/GameObject/GameObject.cpp').read_text();a=s.index('void GameObject::CheckRitualList(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
method=s[a:b]
code=r"""
#include <cassert>
#include <map>
#include <set>
#include <initializer_list>
using uint32=unsigned;using GuidSet=std::set<int>;constexpr int CURRENT_CHANNELED_SPELL=1;
struct Info{unsigned Id=698;};struct Spell{Info info;Info*m_spellInfo=&info;};struct Player{Spell spell;bool channel=true,area=true,risk=false,combat=false;Spell*GetCurrentSpell(int){return channel?&spell:nullptr;}bool HasAura(int id){return id==1004019&&risk;}bool IsInCombat(){return combat;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct GameObject;namespace ObjectAccessor{std::map<int,Player*>players;Player*GetPlayer(GameObject&,int guid){auto i=players.find(guid);return i==players.end()?nullptr:i->second;}}
struct GameObject{unsigned entry=194108,spell=698;struct Template{struct Ritual{unsigned animSpell=0;}summoningRitual;}info;GuidSet m_unique_users;int GetOwnerGUID(){return 1;}unsigned GetEntry(){return entry;}unsigned GetSpellId(){return spell;}Template const*GetGOInfo(){return &info;}void CheckRitualList();};
@METHOD@
int main(){Player good,wrong,stopped,risk,combat;wrong.spell.info.Id=1;stopped.channel=false;risk.risk=true;combat.combat=true;ObjectAccessor::players={{2,&good},{3,&wrong},{4,&stopped},{5,&risk},{6,&combat}};
for(unsigned entry:{194108u,179944u,1u})for(bool area:{false,true}){risk.area=combat.area=area;GameObject go;go.entry=entry;go.m_unique_users={1,2,3,4,5,6,7};go.CheckRitualList();GuidSet expected={1,2};if(!area||entry==1){expected.insert(5);expected.insert(6);}assert(go.m_unique_users==expected);go.CheckRitualList();assert(go.m_unique_users==expected);}
GameObject animation;animation.info.summoningRitual.animSpell=32783;animation.m_unique_users={1,2};animation.CheckRitualList();assert(animation.m_unique_users==GuidSet{1});good.spell.info.Id=32783;animation.m_unique_users={1,2};animation.CheckRitualList();assert((animation.m_unique_users==GuidSet{1,2}));GameObject empty;empty.CheckRitualList();assert(empty.m_unique_users.empty());
}
""".replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native CheckRitualList: owner preserved, actual ritual/animation channel required, missing/stopped/wrongchannel participants pruned, Area52 Risk/combat rejected for both actualritual objects, otherrealm/object/idempotence controls preserved. Player lookup and channel lifetime transport adapted.')
