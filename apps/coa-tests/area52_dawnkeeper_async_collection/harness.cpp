struct Player;
struct Field{uint32 value=0;template<class T>T Get(){return T(value);}};
struct Result{std::vector<Field> rows;std::size_t index=0;Field* Fetch(){return &rows[index];}bool NextRow(){return ++index<rows.size();}};
using PreparedQueryResult=std::shared_ptr<Result>;
struct QueryProcessor{std::function<void(PreparedQueryResult)> callback;unsigned queued=0;void AddCallback(std::function<void(PreparedQueryResult)> f){callback=f;++queued;}void Flush(PreparedQueryResult r){auto f=callback;callback={};assert(f);f(r);}};
struct WorldSession{Player* owner=nullptr;QueryProcessor processor;uint32 GetAccountId(){return 1;}bool IsBot()const{return false;}Player* GetPlayer(){return owner;}QueryProcessor& GetQueryProcessor(){return processor;}};
constexpr int CHAR_SEL_FREEPICK_MYSTIC_COLLECTION=1;
struct Statement{void SetData(int,uint32){}};
struct Pending{template<class F>std::function<void(PreparedQueryResult)> WithPreparedCallback(F f){return f;}};
struct Database{Statement statement;Statement* GetPreparedStatement(int){return &statement;}Pending AsyncQuery(Statement*){return {};}}CharacterDatabase;
@BASE@
void AddTestAccess(Player*,std::set<uint32>&){}void SendKnown(Player*,State const&){}
@LOAD@

std::array<std::pair<uint32,uint32>,9> chosen{{{81520,1},{986084,1},{979164,1},{979202,1},{920237,3},{920359,3},{916266,3},{947509,3},{965385,1}}};
PreparedQueryResult collection(){auto r=std::make_shared<Result>();for(auto[id,count]:chosen)r->rows.push_back({id});r->rows.push_back({999});return r;}
void selected(Player&p){p.slots.fill(0);unsigned slot=0;for(auto[id,count]:chosen)for(unsigned n=0;n<count;++n)p.slots[slot++]=id;}
void expect(Player&p){for(auto[id,count]:chosen)assert(p.auras.at(id).count==count);assert(p.CustomData.state.Known.size()==9);}
int main(){for(auto[id,count]:chosen)Data.BySpell[id]=0;
 Player p;selected(p);p.auras[920237].count=1;Load(&p);assert(p.sharedCalls==0);assert(!p.CustomData.state.Loaded&&p.CustomData.state.Busy&&!p.auras.contains(81520));Load(&p);assert(p.session.processor.queued==1);p.session.processor.Flush(collection());expect(p);assert(p.sharedCalls==1&&p.auras.size()==9);
 for(auto[id,count]:chosen){p.auras.erase(id);Synchronize(&p);expect(p);}
 p.auras[986035].count=3;p.auras[854149].count=1;p.auras[54149].count=1;Synchronize(&p);assert(p.auras.contains(986035)&&p.auras.contains(854149));for(auto&id:p.slots)if(id==81520||id==979164)id=0;Synchronize(&p);assert(!p.auras.contains(986035)&&!p.auras.contains(854149)&&p.auras.contains(54149));p.auras.erase(54149);selected(p);Synchronize(&p);expect(p);
 Load(&p);p.session.processor.Flush(collection());expect(p);
 Player restored;restored.slots=p.slots;Load(&restored);restored.session.processor.Flush(collection());expect(restored);
 p.slots.fill(0);Load(&p);p.session.processor.Flush(collection());assert(p.auras.empty());
 selected(p);Load(&p);p.session.processor.Flush(collection());expect(p);Load(&p);p.session.processor.Flush(nullptr);assert(p.CustomData.state.Known.empty()&&p.auras.empty());assert(p.known.contains(2842)&&p.known.contains(56641));
 selected(p);Load(&p);p.session.processor.Flush(collection());expect(p);p.investment=false;Synchronize(&p);assert(p.auras.empty());p.investment=true;Synchronize(&p);expect(p);
 Player wrongGuid;selected(wrongGuid);Load(&wrongGuid);++wrongGuid.guid;wrongGuid.session.processor.Flush(collection());assert(!wrongGuid.CustomData.state.Loaded&&wrongGuid.auras.empty()&&wrongGuid.sharedCalls==0);
 Player wrongGeneration;selected(wrongGeneration);Load(&wrongGeneration);++wrongGeneration.CustomData.state.Generation;wrongGeneration.session.processor.Flush(collection());assert(!wrongGeneration.CustomData.state.Loaded&&wrongGeneration.auras.empty()&&wrongGeneration.sharedCalls==0);
 Player switchedOwner;Load(&switchedOwner);switchedOwner.session.owner=nullptr;switchedOwner.session.processor.Flush(collection());assert(!switchedOwner.CustomData.state.Loaded);
 Player independentItem;independentItem.auras[986035].item=true;independentItem.auras[854149].item=true;Load(&independentItem);independentItem.session.processor.Flush(nullptr);assert(independentItem.auras.contains(986035)&&independentItem.auras.contains(854149)&&independentItem.CustomData.state.Applied.empty());
 Player foreign;foreign.auras[986035].casterGuid=99;Load(&foreign);foreign.session.processor.Flush(nullptr);assert(foreign.auras.contains(986035));
 Player other;other.area=false;Load(&other);assert(!other.session.processor.callback&&!other.CustomData.state.Busy&&other.sharedCalls==0);
}
