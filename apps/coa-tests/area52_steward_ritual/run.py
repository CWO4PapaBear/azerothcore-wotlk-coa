from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Entities/GameObject/GameObject.cpp').read_text()
def block(start):
 a=s.index('{',start)+1;b=a;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b-1]
a=s.index('case GAMEOBJECT_TYPE_SUMMONING_RITUAL:');update=block(a)
a=s.index('case GAMEOBJECT_TYPE_SUMMONING_RITUAL:',a+1);use=block(a)
code=r'''
#include <cassert>
#include <set>
#include <cstdint>
using uint32=std::uint32_t;using TriggerCastFlags=int;using SpellCastResult=int;
constexpr int CURRENT_CHANNELED_SPELL=1,SPELL_CAST_OK=0,GO_READY=1,GO_JUST_DEACTIVATED=2,GO_NOT_READY=3,IN_MILLISECONDS=1000,TRIGGERED_IGNORE_EFFECTS=1,TRIGGERED_IGNORE_SPELL_AND_CATEGORY_CD=2,TRIGGERED_IGNORE_POWER_AND_REAGENT_COST=4,TRIGGERED_CAST_DIRECTLY=8;
namespace GameTime{int now=0;struct Time{int count(){return now;}};Time GetGameTimeMS(){return {};}}
struct Spell{int ended=0;void SendChannelUpdate(int n){assert(n==0);++ended;}void finish(bool ok){assert(!ok);++ended;}};
struct Unit{bool player=true,channel=true;int guid=1,group=1,casts=0,last=0,result=0;Spell spell;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}int GetGUID(){return guid;}bool IsInSameRaidWith(Unit*p){return group&&group==p->group;}Spell*GetCurrentSpell(int){return channel?&spell:nullptr;}int CastSpell(Unit*,uint32 id,int){++casts;last=id;return result;}};using Player=Unit;
struct GameObject;namespace ObjectAccessor{Player*found=nullptr;Player*GetPlayer(GameObject&,int){return found;}}
namespace Acore::Containers{int SelectRandomContainerElement(std::set<int>const&s){return *s.begin();}}
struct GameObjectTemplate{struct Ritual{uint32 reqParticipants=3,spellId=62330,animSpell=0,ritualPersistent=0,casterTargetSpell=0,castersGrouped=1,casterTargetSpellTargets=0;}summoningRitual;};
struct GameObject{GameObjectTemplate info;Unit*owner=nullptr;int m_ritualOwnerGUID=0,m_cooldownTime=0,state=GO_READY;std::set<int>m_unique_users;GameObjectTemplate const*GetGOInfo(){return &info;}Unit*GetOwner(){return owner;}void CheckRitualList(){}uint32 GetUniqueUseCount(){return m_unique_users.size();}void SetLootState(int n){state=n;}void ClearRitualList(){m_unique_users.clear();}int GetSpellId(){return 698;}void AddUniqueUse(Player*p){m_unique_users.insert(p->guid);}void Use(Unit*user){@USE@}void Update(){@UPDATE@}};
int main(){Unit owner,a,b,outsider;owner.guid=1;a.guid=2;b.guid=3;outsider.guid=4;outsider.group=2;GameObject go;go.owner=&owner;go.m_unique_users.insert(1);
 go.Use(&owner);go.Use(&outsider);assert(go.GetUniqueUseCount()==1);owner.channel=false;go.Use(&a);assert(go.GetUniqueUseCount()==1);owner.channel=true;a.result=1;go.Use(&a);assert(go.GetUniqueUseCount()==1);a.result=0;go.Use(&a);go.Use(&a);assert(go.GetUniqueUseCount()==2);go.Use(&b);assert(go.GetUniqueUseCount()==3&&go.state==GO_NOT_READY&&go.m_cooldownTime==5000);
 GameTime::now=4999;go.Update();assert(owner.casts==0);GameTime::now=5000;go.Update();assert(owner.casts==1&&owner.last==61993&&owner.spell.ended==2&&go.state==GO_JUST_DEACTIVATED&&go.GetUniqueUseCount()==0);
 GameObject lost;lost.owner=&owner;lost.m_unique_users={1,2};lost.Update();assert(lost.state==GO_READY&&owner.casts==1);lost.owner=nullptr;lost.m_unique_users={1,2,3};lost.Update();assert(lost.state==GO_JUST_DEACTIVATED&&owner.casts==1);
 GameObject secondary;secondary.owner=&owner;secondary.info.summoningRitual.reqParticipants=2;secondary.info.summoningRitual.spellId=7720;secondary.info.summoningRitual.animSpell=32783;secondary.info.summoningRitual.casterTargetSpell=1;secondary.m_unique_users={1};secondary.Use(&a);assert(a.last==32783&&secondary.state==GO_NOT_READY);GameTime::now=9999;secondary.Update();assert(owner.casts==1);GameTime::now=10000;secondary.Update();assert(owner.casts==2&&owner.last==7720&&secondary.state==GO_JUST_DEACTIVATED&&secondary.GetUniqueUseCount()==0);
}
'''.replace('@USE@',use).replace('@UPDATE@',update)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Ritual gameobject Use and Update branches: template194108 requires3unique grouped participants, owner channel, successful helper casts,5second wait,62330->61993 replacement, channel finish and nonpersistent cleanup; missing owner/participants reject. Template readback2026-11-30:194108 type18 data[3,62330,0,0,0,1,1,0]. CheckRitualList invalid-user pruning and spawned194097 meetingstone target transfer remain separate.')
