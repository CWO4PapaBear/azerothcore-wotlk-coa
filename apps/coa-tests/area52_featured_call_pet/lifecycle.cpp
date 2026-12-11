#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <functional>
#include <map>
#include <memory>
#include <optional>
#include <string>
#include <vector>
#include <iostream>
using uint32=std::uint32_t;
using uint8=std::uint8_t;
using uint64=std::uint64_t;
constexpr int HUNTER_PET=1,PET_SAVE_AS_CURRENT=0,PET_SAVE_AS_DELETED=-1,PET_SAVE_FIRST_STABLE_SLOT=1;
using PetSaveMode=int;
struct DataMap { struct Base { virtual ~Base()=default; }; std::unique_ptr<Base> value;
 template<class T>T* Get(char const*)const{return static_cast<T*>(value.get());}
 template<class T>T* GetDefault(char const* k){if(!value)value=std::make_unique<T>();return Get<T>(k);}
};
struct Guid { uint32 v=1;uint32 GetCounter()const{return v;}bool operator==(Guid const&)const=default; };
enum Statements { CHAR_SEL_A52_DRAFT_PET,CHAR_DEL_A52_BORROWED_PET,CHAR_UPD_A52_REVOKED_PET,
 CHAR_UPD_CHAR_PET_SLOT_BY_ID,CHAR_INS_A52_DRAFT_PET,CHAR_DEL_A52_DRAFT_PET,CHAR_SAVE_PET };
struct Statement { int id;std::array<uint64,8> data{};template<class T>void SetData(int n,T v){data[n]=v;} };
struct Tx {std::vector<Statement> statements;void Append(Statement* s){statements.push_back(*s);delete s;} };
struct Field {uint64 v=0;template<class T>T Get(){return T(v);} };
struct Result {std::array<Field,11> f;Field* Fetch(){return f.data();}};
using PreparedQueryResult=std::shared_ptr<Result>;
struct Query {Statement s;std::function<void(PreparedQueryResult)> cb;template<class T>Query WithPreparedCallback(T f){cb=f;return *this;} };
struct PetRow {uint32 entry=0,slot=0,owner=1;};
struct LeaseRow {uint32 number=0,previous=0,revision=0;uint64 build=0;bool permanent=false;};
struct Database {
 std::map<uint32,PetRow> pets;std::optional<LeaseRow> lease;bool fail=false;bool earned=false;uint32 earnedEntry=0;
 Statement* GetPreparedStatement(int id){return new Statement{id,{}};}
 std::shared_ptr<Tx> BeginTransaction(){return std::make_shared<Tx>();}
 std::shared_ptr<Tx> AsyncCommitTransaction(std::shared_ptr<Tx> t){return t;}
 Query AsyncQuery(Statement* s){Query q{*s,{}};delete s;return q;}
 void apply(Statement const& s){auto const& d=s.data;switch(s.id){
 case CHAR_INS_A52_DRAFT_PET:assert(!lease);lease=LeaseRow{uint32(d[1]),uint32(d[2]),uint32(d[4]),d[3],earned&&d[5]==1&&d[6]==25&&d[7]==2};break;
 case CHAR_SAVE_PET:pets[d[0]]={uint32(d[1]),0,1};break;
 case CHAR_DEL_A52_BORROWED_PET:if(lease&&lease->number==d[1]&&!lease->permanent)pets.erase(d[1]);break;
 case CHAR_UPD_A52_REVOKED_PET:if(lease&&lease->number==d[1]&&!lease->permanent)lease->number=0;break;
 case CHAR_DEL_A52_DRAFT_PET:if(lease&&!lease->permanent&&lease->number==d[1])lease.reset();break;
 case CHAR_UPD_CHAR_PET_SLOT_BY_ID:pets.at(d[2]).slot=d[0];break;
 default:assert(false);}}
 void Execute(Statement* s){apply(*s);delete s;}
} CharacterDatabase;
struct PetStable {struct PetInfo {uint32 PetNumber=0;int Type=HUNTER_PET;};
 std::optional<PetInfo> CurrentPet;std::array<std::optional<PetInfo>,4> StabledPets;
 std::vector<PetInfo> UnslottedPets;std::size_t MaxStabledPets=4;
};
struct Player;
struct Processor {std::vector<Query> queries;void AddCallback(Query q){queries.push_back(q);} };
struct Callback {std::shared_ptr<Tx> tx;std::function<void(bool)> cb;void AfterComplete(std::function<void(bool)> f){cb=f;} };
struct Session {Player* p=nullptr;Processor processor;std::vector<std::unique_ptr<Callback>> transactions;
 Player* GetPlayer(){return p;}bool bot=false;bool IsBot(){return bot;}Processor& GetQueryProcessor(){return processor;}
 Callback& AddTransactionCallback(std::shared_ptr<Tx> t){transactions.push_back(std::make_unique<Callback>(Callback{t,{}}));return *transactions.back();}
 void complete(){auto ts=std::move(transactions);transactions.clear();for(auto& t:ts){if(!CharacterDatabase.fail)for(auto& s:t->tx->statements)CharacterDatabase.apply(s);t->cb(!CharacterDatabase.fail);}auto qs=std::move(processor.queries);processor.queries.clear();for(auto& q:qs){auto r=std::make_shared<Result>();auto l=CharacterDatabase.lease;if(l){r->f={Field{l->number},Field{l->previous},Field{l->build},Field{l->revision},Field{l->permanent},Field{CharacterDatabase.pets.contains(l->number)},Field{!l->number},Field{CharacterDatabase.pets.contains(l->number)?CharacterDatabase.pets[l->number].entry:0}};}if(CharacterDatabase.earned){r->f[8]={25};r->f[9]={2};r->f[10]={CharacterDatabase.earnedEntry};}q.cb(r);}}
};
struct Map {void AddToMap(void*,bool){} };
struct Creature {uint32 family=44,type=1;bool IsTameable(bool)const{return true;}};
struct Store {Creature c;Creature const* GetCreatureTemplate(uint32 entry){return entry?&c:nullptr;}} store;
auto* sObjectMgr=&store;
struct Charm {uint32 number;uint32 GetPetNumber(){return number;}};
struct Pet {Player* owner;uint32 entry,spell;Charm charm;Map map;bool removed=false;
 Player* GetOwner()const{return owner;}Charm* GetCharmInfo(){return &charm;}Map* GetMap(){return &map;}
 void* ToCreature(){return this;}void InitTalentForLevel(){}void SavePetToDB(int,std::shared_ptr<Tx> t){auto* s=CharacterDatabase.GetPreparedStatement(CHAR_SAVE_PET);s->SetData(0,charm.number);s->SetData(1,entry);t->Append(s);}
};
namespace Area52Build {struct DraftVanityContext {bool Ready=true;uint64 Build=25;uint32 Revision=2,Pet=UINT32_MAX,Archetype=139;};DraftVanityContext GetDraftVanityContext(Player*);}
struct Player {DataMap CustomData;Session session;PetStable stable;Area52Build::DraftVanityContext context;
 bool applies=true,alive=true,combat=false,charm=false,teleport=false,bg=false,arena=false,temporary=false;
 Pet* pet=nullptr;Map map;uint32 next=100,creates=0;std::vector<std::unique_ptr<Pet>> all;
 Player(){session.p=this;}Player* ToPlayer(){return this;}Session* GetSession(){return &session;}Guid GetGUID(){return {};}
 Pet* GetPet(){return pet;}bool GetPetGUID(){return pet;}bool GetCharmGUID(){return charm;}
 bool GetTemporaryUnsummonedPetNumber(){return temporary;}bool IsInCombat(){return combat;}bool IsAlive(){return alive;}
 bool IsBeingTeleported(){return teleport;}bool InBattleground(){return bg;}bool InArena(){return arena;}
 Map* FindMap(){return &map;}bool CanTameExoticPets(){return true;}PetStable& GetOrInitPetStable(){return stable;}
 Pet* CreateTamedPetFrom(uint32 e,uint32 s){assert(!stable.CurrentPet);++creates;all.push_back(std::make_unique<Pet>(Pet{this,e,s,{next++},{},false}));stable.CurrentPet=PetStable::PetInfo{all.back()->charm.number,HUNTER_PET};return all.back().get();}
 void SetMinion(Pet* p,bool){pet=p;}void PetSpellInitialize(){}
 void RemovePet(Pet* p,int mode){p->removed=true;if(pet==p)pet=nullptr;if(mode==-1){CharacterDatabase.pets.erase(p->charm.number);}}
};
namespace Area52Build {DraftVanityContext GetDraftVanityContext(Player* p){return p->context;}}
namespace AscensionFreePick {bool Applies(Player* p){return p->applies;}}
struct ChatHandler {explicit ChatHandler(Session*){}void SendSysMessage(char const*){} };
bool Area52DraftOffersBeast(Player*,uint32 e){return e==9906554||e==24747;}
@SOURCE@
void tick(Player& p){auto* l=p.CustomData.Get<Area52DraftPets::Lease>(Area52DraftPets::Key);if(l)l->Retry={};UpdateArea52DraftPet(&p);p.session.complete();}
void reset(){CharacterDatabase={};}
int main(){
 reset();Player p;assert(!PrepareArea52DraftPetCall(&p));tick(p);assert(PrepareArea52DraftPetCall(&p));
 for(int i=0;i<50;++i)tick(p);assert(p.creates==0);
 uint32 n=0,e=0;assert(Area52DraftPetRewardReady(&p,25,2,n,e)&&!n&&e==9906554);
 assert(SummonArea52DraftPet(&p,883,1));assert(p.creates==1&&p.pet->entry==9906554&&p.pet->spell==883);
 assert(!PrepareArea52DraftPetCall(&p));assert(SummonArea52DraftPet(&p,883,1)&&p.creates==1);
 p.session.complete();tick(p);assert(PrepareArea52DraftPetCall(&p));assert(Area52DraftPetRewardReady(&p,25,2,n,e)&&n==100&&e==9906554);
 auto* existing=p.pet;p.pet=nullptr;for(int i=0;i<50;++i)tick(p);assert(p.creates==1&&!p.pet);
 assert(SummonArea52DraftPet(&p,883,1)&&p.creates==1);p.pet=existing;
 auto& l=*p.CustomData.Get<Area52DraftPets::Lease>(Area52DraftPets::Key);
 l.Loaded=false;assert(!PrepareArea52DraftPetCall(&p));tick(p);assert(PrepareArea52DraftPetCall(&p));
 p.stable.StabledPets[0]=PetStable::PetInfo{77,HUNTER_PET};CharacterDatabase.pets[77]={2031,1,1};
 p.context.Revision=3;assert(!PrepareArea52DraftPetCall(&p));tick(p);tick(p);tick(p);tick(p);
 assert(!p.pet&&existing->removed&&CharacterDatabase.pets.contains(77)&&!CharacterDatabase.pets.contains(100));
 for(int i=0;i<20;++i)tick(p);assert(p.creates==1);assert(PrepareArea52DraftPetCall(&p));
 assert(SummonArea52DraftPet(&p,883,1));CharacterDatabase.fail=true;p.session.complete();assert(!p.pet&&!p.stable.CurrentPet&&!CharacterDatabase.lease);CharacterDatabase.fail=false;
 for(int i=0;i<20;++i)tick(p);assert(p.creates==2&&CharacterDatabase.pets.contains(77));
 assert(SummonArea52DraftPet(&p,883,1));p.session.complete();tick(p);assert(p.creates==3&&p.pet);
 p.context.Build=0;tick(p);tick(p);tick(p);tick(p);assert(!p.pet&&CharacterDatabase.pets.contains(77));
 assert(!SummonArea52DraftPet(&p,883,1));
 reset();Player q;tick(q);q.combat=true;assert(SummonArea52DraftPet(&q,883,1)&&!q.creates);q.combat=false;
 q.temporary=true;assert(SummonArea52DraftPet(&q,883,1)&&!q.creates);q.temporary=false;
 q.context.Ready=false;assert(!PrepareArea52DraftPetCall(&q));q.context.Ready=true;
 assert(!SummonArea52DraftPet(&q,884,3)&&!q.creates);
 assert(SummonArea52DraftPet(&q,883,1));q.session.complete();tick(q);auto& lease=*q.CustomData.Get<Area52DraftPets::Lease>(Area52DraftPets::Key);
 lease.ClaimPending=true;assert(!PrepareArea52DraftPetCall(&q));lease.ClaimPending=false;
 ConfirmArea52DraftPetReward(&q,25,2);CharacterDatabase.lease->permanent=true;q.context.Build=0;tick(q);assert(q.pet&&PrepareArea52DraftPetCall(&q));
 q.pet=nullptr;for(int i=0;i<20;++i)tick(q);assert(!q.pet&&q.creates==1);
 reset();Player abandoned;tick(abandoned);assert(SummonArea52DraftPet(&abandoned,883,1));abandoned.session.complete();tick(abandoned);
 abandoned.pet=nullptr;abandoned.stable.CurrentPet.reset();CharacterDatabase.pets.clear();
 assert(!PrepareArea52DraftPetCall(&abandoned));for(int i=0;i<8;++i)tick(abandoned);
 assert(!abandoned.pet&&abandoned.creates==1&&PrepareArea52DraftPetCall(&abandoned));
 assert(SummonArea52DraftPet(&abandoned,883,1)&&abandoned.creates==2);
 abandoned.session.complete();tick(abandoned);
 reset();Player other;other.applies=false;tick(other);assert(PrepareArea52DraftPetCall(&other)&&!SummonArea52DraftPet(&other,883,1)&&!other.creates);
 reset();Player deferred;tick(deferred);assert(Area52DraftPetRewardReady(&deferred,25,2,n,e)&&!n&&e==9906554);
 CharacterDatabase.earned=true;ConfirmArea52DraftPetReward(&deferred,25,2);tick(deferred);
 assert(SummonArea52DraftPet(&deferred,883,1));deferred.session.complete();tick(deferred);
 assert(CharacterDatabase.lease->permanent);deferred.context.Build=0;for(int i=0;i<10;++i)tick(deferred);
 assert(deferred.pet&&CharacterDatabase.pets.contains(deferred.pet->charm.number));
 deferred.CustomData.value.reset();tick(deferred);assert(PrepareArea52DraftPetCall(&deferred)&&deferred.pet);
 reset();Player left;tick(left);assert(Area52DraftPetRewardReady(&left,25,2,n,e)&&!n&&e==9906554);
 CharacterDatabase.earned=true;CharacterDatabase.earnedEntry=e;
 ConfirmArea52DraftPetReward(&left,25,2);left.context.Build=0;tick(left);
 assert(SummonArea52DraftPet(&left,883,1));left.session.complete();tick(left);
 assert(CharacterDatabase.lease->permanent&&left.pet->entry==9906554);
 left.CustomData.value.reset();tick(left);for(int i=0;i<10;++i)tick(left);assert(left.pet&&left.creates==1);
 reset();Player bot;bot.session.bot=true;tick(bot);assert(PrepareArea52DraftPetCall(&bot)&&!SummonArea52DraftPet(&bot,883,1));
 std::cout<<"PASS actual Draft lifecycle: idle never summons, explicit grant, repeated call/save guard, dismiss/login, revoke, existing stable preservation, failed transaction without retries, reward without summon, permanent pet and realm isolation\n";
}
