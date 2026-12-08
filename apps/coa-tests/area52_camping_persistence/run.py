from pathlib import Path
import subprocess,tempfile,os
r=Path(__file__).resolve().parents[3]
s=(r/'modules/mod-coa-camping/src/CoACamping.cpp').read_text()
def block(marker):
    a=s.index(marker);i=s.index('{',a);n=1;j=i+1
    while n:n+=(s[j]=='{')-(s[j]=='}');j+=1
    return s[a:j]
prefix=r'''
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <map>
#include <memory>
#include <vector>
#include <string>
#include "CoACampingMapping.h"
using namespace CoACamping;
using uint8=uint8_t;using uint32=uint32_t;using uint64=uint64_t;
struct Setting{uint32 value=0;};using PlayerSettingVector=std::vector<Setting>;
struct Transaction{int count=0;template<class...T>void Append(T...){++count;}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Database{CharacterDatabaseTransaction BeginTransaction(){return std::make_shared<Transaction>();}} CharacterDatabase;
std::vector<bool> outcomes;int commits=0;bool CommitCamping(CharacterDatabaseTransaction t){assert(t->count>0);assert(commits<int(outcomes.size()));return outcomes[commits++];}
namespace PlayerSettingsStore{int PrepareReplaceStatement(uint32,char const*,PlayerSettingVector const&){return 1;}}
struct Guid{uint32 n;uint32 GetCounter(){return n;}};
struct Item{uint32 id,guid,count;bool trade=false;uint32 GetEntry(){return id;}uint32 GetCount(){return count;}Guid GetGUID(){return {guid};}bool IsInTrade(){return trade;}};
struct Bag{std::vector<Item*> items;uint32 GetBagSize(){return items.size();}Item* GetItemByPos(uint32 i){return items[i];}};
constexpr int EQUIPMENT_SLOT_START=0,INVENTORY_SLOT_ITEM_END=4,KEYRING_SLOT_START=4,CURRENCYTOKEN_SLOT_END=5,INVENTORY_SLOT_BAG_START=5,INVENTORY_SLOT_BAG_END=6,INVENTORY_SLOT_BAG_0=0,PLAYER_NEXT_LEVEL_XP=1,CONFIG_MAX_PLAYER_LEVEL=2,RATE_REST_MAX_BONUS=3;
struct Player{std::map<int,Item*> items;Bag bag;PlayerSettingVector settings;float rest=0;uint32 level=20;int notices=0;Item* GetItemByPos(int,int slot){return items.contains(slot)?items[slot]:nullptr;}Bag* GetBagByPos(int){return &bag;}Guid GetGUID(){return {900010};}PlayerSettingVector const* FindPlayerSettings(char const*){return &settings;}bool dirty=true;bool snapshotValid=true;bool AppendInventoryAndGoldSnapshot(CharacterDatabaseTransaction t){assert(dirty);t->Append(1);return snapshotValid;}void SaveToDB(CharacterDatabaseTransaction t,bool,bool){t->Append(1);}void DestroyItemCount(Item* item,uint32& n,bool){assert(commits==1&&outcomes[0]);assert(item->count>=n);item->count-=n;}float GetRestBonus(){return rest;}uint32 GetUInt32Value(int){return 10000;}uint32 GetLevel(){return level;}void SetRestBonus(float f){assert(commits==1&&outcomes[0]);rest=f;}};
struct {bool AllowSoloContributions=true;uint32 ContributionCooldownSeconds=3600,TentCooldownSeconds=3600;float TentRestedPercent=5;} Settings;
struct World{int getIntConfig(int){return 80;}float getRate(int){return 1.5f;}} world;auto sWorld=&world;
uint64 NowSeconds(){return 1000;}
uint64 ReadSettingPair(Player* p,uint32 i){return p->settings.size()>i+1?uint64(p->settings[i].value)|(uint64(p->settings[i+1].value)<<32):0;}
void WriteSettingPair(Player* p,uint32 i,uint64 n){assert(commits==1&&outcomes[0]);p->settings.resize(std::max(p->settings.size(),size_t(i+2)));p->settings[i].value=uint32(n);p->settings[i+1].value=uint32(n>>32);}
bool CooldownActive(uint64 d,uint64 n){return d>n;}
void Message(Player* p,char const*){++p->notices;}
'''
main=r'''
int main(){
for(int scenario=0;scenario<2;++scenario){Player p;Item a{2447,1,1},b{765,2,3};p.items[0]=&a;p.bag.items={&b};Settings.AllowSoloContributions=false;commits=0;outcomes={scenario==1};bool ok=PayContribution(&p,Features[0]);assert(p.dirty);assert(ok==(scenario==1));assert(a.count==(ok?0:1)&&b.count==(ok?2:3));assert(ReadSettingPair(&p,0)==(ok?4600:0));}
{Player p;Item a{2447,1,1},b{765,2,1,true};p.items[0]=&a;p.items[1]=&b;commits=0;outcomes={};assert(!PayContribution(&p,Features[0])&&commits==0&&a.count==1);}
{Player p;Item a{2447,1,1},b{765,2,1};p.items[0]=&a;p.items[1]=&b;Settings.AllowSoloContributions=true;p.settings.resize(2);p.settings[0].value=9999;commits=0;outcomes={true};assert(PayContribution(&p,Features[0]));assert(ReadSettingPair(&p,0)==9999);}
for(int scenario=0;scenario<2;++scenario){Player p;commits=0;outcomes={scenario==1};RewardTent(&p);assert(p.rest==(scenario==1?500:0));assert(ReadSettingPair(&p,4)==(scenario==1?4600:0));assert(p.notices==(scenario==1?1:0));}
{Player p;p.rest=700;commits=0;outcomes={};RewardTent(&p);assert(commits==0&&p.rest==700);p.rest=0;p.level=80;RewardTent(&p);assert(commits==0&&p.rest==0);}
}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d);(p/'test.cpp').write_text(prefix+block('PlayerSettingVector UpdatedSettings(')+block('bool PayContribution(')+block('void RewardTent(')+main)
    subprocess.run(['g++','-std=c++20','-I'+str(r/'modules/mod-coa-camping/src'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
assert 'AsyncCommitTransaction(transaction).m_future.get()' in block('bool CommitCamping(')
assert 'AppendInventoryAndGoldSnapshot(transaction)' in block('bool PayContribution(')
assert 'SaveToDB(' not in block('void RewardTent(')
storage=(r/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
snapshot=storage[storage.index('bool Player::AppendInventoryAndGoldSnapshot('):storage.index('void Player::SaveInventoryAndGoldToDB(')]
assert 'item->AppendSaveSnapshot(trans)' in snapshot and 'm_itemUpdateQueue.clear' not in snapshot
item=(r/'src/server/game/Entities/Item/Item.cpp').read_text()
assert 'SaveToDB(trans, true)' in item and 'if (!preserveState)\n        SetState(ITEM_UNCHANGED)' in item
db=(r/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
assert 'PrepareStatement(CHAR_REP_CHAR_SETTINGS, "REPLACE INTO character_settings (guid, source, data) VALUES (?, ?, ?)", CONNECTION_ASYNC)' in db
cleanup_prefix=r'''
#include <cassert>
#include <map>
#include <vector>
#include <cstdint>
#include "CoACampingMapping.h"
#include "CoACampingRules.h"
using namespace CoACamping;
struct ObjectGuid{int n=0;void Clear(){n=0;}auto operator<=>(ObjectGuid const&)const=default;};
struct PlayerState{ObjectGuid ActiveFire,MenuController;uint64_t MenuCampId=0;RestProgress Rest,TentRest;};
struct Player{struct Data{PlayerState state;template<class T>T* Get(char const*){return &state;}}CustomData;};
struct GameObject{int deleted=0;GameObject* trap=nullptr;void Delete(){++deleted;}GameObject* GetLinkedTrap(){return trap;}};
struct Creature{int removed=0;void DespawnOrUnsummon(){++removed;}};
struct Attachment{Feature Kind;ObjectGuid Guid;};
struct Camp{uint64_t Id;ObjectGuid Controller,RewardCaster;std::vector<Attachment> Attachments;};
struct MapState{std::map<ObjectGuid,Camp>Camps;};
struct Map{MapState state;struct Ref{Player* p;Player* GetSource()const{return p;}};std::vector<Ref> players;std::map<ObjectGuid,GameObject>objects;std::map<ObjectGuid,Creature>creatures;auto const& GetPlayers(){return players;}GameObject* GetGameObject(ObjectGuid g){auto p=objects.find(g);return p==objects.end()?nullptr:&p->second;}Creature* GetCreature(ObjectGuid g){auto p=creatures.find(g);return p==creatures.end()?nullptr:&p->second;}};
MapState* FindState(Map* m){return &m->state;}
'''
cleanup_main=r'''
int main(){Map m;Player p,other;auto& st=p.CustomData.state;st.ActiveFire={1};st.MenuController={2};st.MenuCampId=7;st.Rest.CampId=7;st.TentRest.CampId=7;other.CustomData.state.ActiveFire={99};m.players={{&p},{&other}};m.state.Camps[{1}]={7,{2},{3},{{Feature::Candle,{4}},{Feature::RepairBot,{5}}}};m.objects[{1}]={};m.objects[{2}]={};m.objects[{4}]={};m.objects[{6}]={};m.objects[{1}].trap=&m.objects[{6}];m.creatures[{3}]={};m.creatures[{5}]={};RemoveCamp(&m,{1},true);assert(m.state.Camps.empty());assert(st.ActiveFire.n==0&&st.MenuController.n==0&&st.MenuCampId==0&&st.Rest.CampId==0&&st.TentRest.CampId==0);assert(other.CustomData.state.ActiveFire.n==99);for(auto& [id,o]:m.objects)assert(o.deleted==1);for(auto& [id,c]:m.creatures)assert(c.removed==1);RemoveCamp(&m,{1},true);for(auto& [id,o]:m.objects)assert(o.deleted==1);}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d);(p/'test.cpp').write_text(cleanup_prefix+block('void RemoveCamp(')+cleanup_main)
    subprocess.run(['g++','-std=c++20','-I'+str(r/'modules/mod-coa-camping/src'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS production contribution/tent bodies: commit failure preserves counts/settings and dirty state, exact multi-material debit after acknowledgment, traded-stack rejection, solo deadline preservation, max-level/larger-rest exclusion; ASYNC settings registration and state-preserving native snapshot path.')
print('PASS production camp cleanup: props, bots, controller, helper and linked trap removed once; rest/menu reset; other camp preserved.')
