struct Player;
struct Field{uint32 value=0;template<class T>T Get(){return T(value);}};
struct Result{std::vector<Field> rows;std::size_t index=0;Field* Fetch(){return &rows[index];}bool NextRow(){return ++index<rows.size();}};
using PreparedQueryResult=std::shared_ptr<Result>;
struct QueryProcessor{std::function<void(PreparedQueryResult)> callback;unsigned queued=0;void AddCallback(std::function<void(PreparedQueryResult)> f){callback=f;++queued;}void Flush(PreparedQueryResult r){auto f=callback;callback={};assert(f);f(r);}};
struct WorldSession{Player* owner=nullptr;QueryProcessor processor;uint32 GetAccountId(){return 1;}Player* GetPlayer(){return owner;}QueryProcessor& GetQueryProcessor(){return processor;}};
constexpr int CHAR_SEL_FREEPICK_MYSTIC_COLLECTION=1;
struct Statement{void SetData(int,uint32){}};
struct Pending{template<class F>std::function<void(PreparedQueryResult)> WithPreparedCallback(F f){return f;}};
struct Database{Statement statement;Statement* GetPreparedStatement(int){return &statement;}Pending AsyncQuery(Statement*){return {};}}CharacterDatabase;
@BASE@
void AddTestAccess(Player*,std::set<uint32>&){}void SendKnown(Player*,State const&){}
@LOAD@
constexpr std::array<uint32,3> selectedIds{954035,954218,982875};
PreparedQueryResult collection(){auto r=std::make_shared<Result>();for(uint32 id:selectedIds)r->rows.push_back({id});r->rows.push_back({999});return r;}
void selected(Player& p){p.slots.fill(0);for(unsigned i=0;i<selectedIds.size();++i)p.slots[i]=selectedIds[i];}
void assertSelected(Player const& p){assert(p.auras.size()==3);for(uint32 id:selectedIds){assert(p.auras.contains(id)&&p.auras.at(id).count==1);}assert(p.CustomData.state.Applied.size()==3);}
int main(){Data.BySpell.clear();for(uint32 id:selectedIds)Data.BySpell[id]=0;
 Player p;selected(p);p.auras[954035].count=3;Load(&p);assert(p.sharedCalls==0&&p.stormCalls==0);assert(!p.CustomData.state.Loaded&&p.CustomData.state.Busy&&!p.auras.contains(982875));Load(&p);assert(p.session.processor.queued==1);p.session.processor.Flush(collection());assert(p.CustomData.state.Loaded&&!p.CustomData.state.Busy&&p.CustomData.state.Known.size()==3);assert(p.sharedCalls==1&&p.stormCalls==1);assertSelected(p);
 for(uint32 missing:selectedIds){p.auras.erase(missing);Synchronize(&p);assertSelected(p);Synchronize(&p);assertSelected(p);}
 p.slots.fill(0);p.slots[0]=954218;Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[954218].count==1);Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[954218].count==1);
 Load(&p);p.session.processor.Flush(nullptr);assert(p.CustomData.state.Loaded&&p.CustomData.state.Known.empty()&&p.auras.empty());selected(p);Load(&p);p.session.processor.Flush(collection());assertSelected(p);
 Load(&p);auto repeated=p.session.processor.callback;p.session.processor.Flush(collection());auto calls=p.sharedCalls;repeated(collection());assertSelected(p);assert(p.sharedCalls==calls+1&&!p.CustomData.state.Busy); Player stale;for(uint32 id:selectedIds)stale.auras[id].count=4;Load(&stale);stale.session.processor.Flush(collection());assert(stale.auras.empty()&&stale.CustomData.state.Applied.empty());
 Player unowned;selected(unowned);for(uint32 id:selectedIds)unowned.auras[id].count=2;Load(&unowned);auto partial=collection();partial->rows.erase(partial->rows.begin());unowned.session.processor.Flush(partial);assert(unowned.auras.empty()&&!unowned.CustomData.state.Known.contains(954035));
 Player investment;selected(investment);investment.investment=false;Load(&investment);investment.session.processor.Flush(collection());assert(investment.auras.empty());investment.investment=true;Synchronize(&investment);assertSelected(investment);
 Player wrongGuid;selected(wrongGuid);Load(&wrongGuid);++wrongGuid.guid;wrongGuid.session.processor.Flush(collection());assert(!wrongGuid.CustomData.state.Loaded&&wrongGuid.auras.empty()&&wrongGuid.sharedCalls==0);
 Player wrongGeneration;selected(wrongGeneration);Load(&wrongGeneration);++wrongGeneration.CustomData.state.Generation;wrongGeneration.session.processor.Flush(collection());assert(!wrongGeneration.CustomData.state.Loaded&&wrongGeneration.auras.empty()&&wrongGeneration.sharedCalls==0);
 Player switchedOwner;Load(&switchedOwner);switchedOwner.session.owner=nullptr;switchedOwner.session.processor.Flush(collection());assert(!switchedOwner.CustomData.state.Loaded);
 for(uint32 id:selectedIds){Player independentItem;independentItem.auras[id].item=true;Load(&independentItem);independentItem.session.processor.Flush(nullptr);assert(independentItem.auras.contains(id)&&independentItem.CustomData.state.Applied.empty());}
 Player other;other.area=false;Load(&other);assert(!other.session.processor.callback&&!other.CustomData.state.Busy&&other.sharedCalls==0);
 Player leaveRealm;selected(leaveRealm);Load(&leaveRealm);leaveRealm.area=false;leaveRealm.session.processor.Flush(collection());assert(leaveRealm.auras.empty());
 Player delayedWorld;selected(delayedWorld);delayedWorld.inWorld=false;Load(&delayedWorld);delayedWorld.session.processor.Flush(collection());assert(delayedWorld.CustomData.state.Loaded&&delayedWorld.auras.empty()&&delayedWorld.sharedCalls==0);delayedWorld.inWorld=true;Synchronize(&delayedWorld);assertSelected(delayedWorld);
 p.alive=false;Synchronize(&p);assert(p.auras.empty());p.alive=true;Synchronize(&p);assertSelected(p);
}
