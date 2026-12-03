#include "Area52FeaturedRewards.h"
#include <cassert>
#include <chrono>
#include <functional>
#include <memory>
#include <set>
#include <string>
#include <vector>
using namespace Area52Build;
using uint32 = std::uint32_t;
using Clock = std::chrono::steady_clock;
struct Guid { uint32 value=1; uint32 GetCounter() const { return value; } bool operator==(Guid const&) const = default; };
struct Statement { template<class T> void SetData(int,T const&) {} };
struct Transaction { int count=0; void Append(Statement*) { ++count; } };
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Field { uint32 value; template<class T> T Get() { return value; } };
struct Rows { std::vector<Field> values; std::size_t index=0; Field* Fetch(){return &values[index];} bool NextRow(){return ++index<values.size();} };
using PreparedQueryResult=std::shared_ptr<Rows>;
struct Query { std::function<void(PreparedQueryResult)> callback; template<class F> Query WithPreparedCallback(F f){callback=f;return *this;} };
struct Database
{
    Statement statement;
    int queries=0, commits=0;
    CharacterDatabaseTransaction last;
    Statement* GetPreparedStatement(int){return &statement;}
    Query AsyncQuery(Statement*){++queries; return {};}
    CharacterDatabaseTransaction BeginTransaction(){return std::make_shared<Transaction>();}
    int AsyncCommitTransaction(CharacterDatabaseTransaction transaction){++commits;last=transaction;return 0;}
} CharacterDatabase;
constexpr int CHAR_SEL_A52_FEATURED_MILESTONES=1, CHAR_INS_A52_FEATURED_MILESTONE=2;
constexpr int CHAR_INS_MAIL=3, CHAR_INS_MAIL_ITEM=4, MAIL_NORMAL=0, MAIL_STATIONERY_GM=0;
constexpr int MAIL_STATE_UNCHANGED=0, DAY=86400;
struct State
{
    bool Draft=true, Loaded=true, Pending=false, Busy=false, RewardsLoaded=false;
    uint32 Generation=1, Revision=1;
    Clock::time_point NextReward{};
    std::set<uint32> RewardLevels;
    struct {std::string Description, Name="Draft", Id="1";} Plan;
};
constexpr char StateKey[]="state";
struct Player;
struct Session
{
    Player* player=nullptr;
    bool bot=false;
    std::function<void(bool)> completion;
    Query query;
    bool IsBot(){return bot;}
    Player* GetPlayer(){return player;}
    Session& GetQueryProcessor(){return *this;}
    void AddCallback(Query value){query=value;}
    Session& AddTransactionCallback(int){return *this;}
    template<class F> void AfterComplete(F f){completion=f;}
};
struct Item
{
    uint32 entry;
    static Item* CreateItem(uint32 id,int,Player*){return new Item{id};}
    Guid GetGUID(){return {entry};}
    uint32 GetEntry(){return entry;}
    void SaveToDB(CharacterDatabaseTransaction& transaction){transaction->Append(nullptr);}
};
struct Mail
{
    uint32 messageID=0,messageType=0,stationery=0,receiver=0,mailTemplateId=0,sender=0,money=0,COD=0,checked=0;
    std::uint64_t deliver_time=0,expire_time=0;
    int state=0;
    std::string subject,body;
    struct Attachment {uint32 item_guid;};
    std::vector<Attachment> items;
    void AddItem(uint32 guid,uint32){items.push_back({guid});}
};
struct Player
{
    State state;
    Session session;
    uint32 level=10, settings[3]{};
    int mailCount=0;
    std::vector<uint32> received,unlocked;
    struct Data {State* state;template<class T> T* Get(char const*){return state;}} CustomData{&state};
    Player(){session.player=this;}
    Session* GetSession(){return &session;}
    Guid GetGUID(){return {};}
    uint32 GetLevel(){return level;}
    struct Setting {uint32 value;};
    Setting GetPlayerSetting(char const*,int index){return {settings[index]};}
    void AddNewMailDeliverTime(std::uint64_t){}
    void AddMail(Mail* mail){++mailCount;delete mail;}
    void AddMItem(Item* item){received.push_back(item->entry);delete item;}
};
struct Area52MilestoneCollection {std::vector<uint32> Items;};
bool ready=false;
bool Area52MilestoneCatalogReady(){return ready;}
void AppendArea52MilestoneUnlock(Player*,uint32 item,CharacterDatabaseTransaction& transaction,Area52MilestoneCollection& c)
{transaction->Append(nullptr);c.Items.push_back(item);}
void ConfirmArea52MilestoneUnlock(Player* player,Area52MilestoneCollection const& c){player->unlocked=c.Items;}
bool ValidateFeaturedRewards(std::string_view description,FeaturedRewardItems& items){return ReadFeaturedRewards(description,items);}
bool ParseId(std::string const& value,std::uint64_t& id){id=std::stoull(value);return true;}
struct ObjectMgr {uint32 GenerateMailID(){return 1;}} objectMgr;
auto* sObjectMgr=&objectMgr;
struct MailMgr {int sent=0;void OnMailSent(uint32){++sent;}} mailMgr;
auto* sMailMgr=&mailMgr;
namespace GameTime {std::chrono::seconds GetGameTime(){return std::chrono::seconds(1);}}
#include "Area52FeaturedRewardMail.inc"
void tick(Player& p){p.state.NextReward={};DeliverFeaturedRewards(&p,p.state);}
void load(Player& p,bool claimed)
{
    tick(p);
    assert(p.state.Busy);
    PreparedQueryResult rows;
    if (claimed){rows=std::make_shared<Rows>();rows->values.push_back({10});}
    p.session.query.callback(rows);
    assert(p.state.RewardsLoaded&&!p.state.Busy);
}
int main()
{
    Player p;
    p.state.Plan.Description="###AREA52_FEATURED_VANITY\n1:0,400,0,0,0,0,0,0,0,0,0,0,0,0\n###AREA52_FEATURED_COSMETICS\n2:100,200,300,500,600,700";
    tick(p);assert(!CharacterDatabase.queries&&!CharacterDatabase.commits);
    ready=true;
    p.state.Loaded=false;tick(p);assert(!CharacterDatabase.queries);
    p.state.Loaded=true;p.state.Pending=true;tick(p);assert(!CharacterDatabase.queries);
    p.state.Pending=false;load(p,false);
    p.level=9;tick(p);assert(!CharacterDatabase.commits);
    p.level=10;tick(p);assert(CharacterDatabase.commits==1&&p.state.Busy);
    assert(p.received.empty()&&p.unlocked.empty()&&p.state.RewardLevels.empty());
    assert(CharacterDatabase.last->count==5);
    p.session.completion(false);
    assert(!p.state.Busy&&!p.state.RewardsLoaded&&p.received.empty()&&p.unlocked.empty());
    load(p,false);tick(p);assert(CharacterDatabase.commits==2);
    p.session.completion(true);
    assert((p.received==std::vector<uint32>{400}));
    assert(p.unlocked==p.received&&p.state.RewardLevels.contains(10)&&p.mailCount==1);
    tick(p);assert(CharacterDatabase.commits==2&&p.mailCount==1);
    Player restored;restored.state.Plan=p.state.Plan;
    load(restored,true);tick(restored);
    assert(CharacterDatabase.commits==2&&restored.received.empty()&&restored.unlocked.empty());
    Player stale;stale.state.Plan=p.state.Plan;load(stale,false);tick(stale);
    ++stale.state.Generation;stale.session.completion(false);
    assert(stale.received.empty()&&stale.unlocked.empty());
}
