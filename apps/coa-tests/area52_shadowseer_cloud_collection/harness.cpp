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

std::array<std::pair<uint32,uint32>,9> chosen{{{977713,1},{977859,1},{414494,1},{92556,1},{966092,3},{965910,3},{917778,3},{781504,3},{918094,3}}};
PreparedQueryResult collection(){auto r=std::make_shared<Result>();for(auto[id,count]:chosen)r->rows.push_back({id});r->rows.push_back({999});return r;}
void selected(Player&p){p.slots.fill(0);unsigned slot=0;for(auto[id,count]:chosen)for(unsigned n=0;n<count;++n)p.slots[slot++]=id;}
void expect(Player&p){assert(p.auras.size()==9);for(auto[id,count]:chosen)assert(p.auras.at(id).count==count);assert(p.CustomData.state.Known.size()==9);}
int main(){for(auto[id,count]:chosen)Data.BySpell[id]=0;
 Player p;selected(p);p.known.insert(30283);p.auras[965910].count=1;Load(&p);assert(p.sharedCalls==0);assert(!p.CustomData.state.Loaded&&p.CustomData.state.Busy&&!p.auras.contains(977713));Load(&p);assert(p.session.processor.queued==1);p.session.processor.Flush(collection());expect(p);assert(p.sharedCalls==1&&p.known.contains(92560));
 p.known.erase(30283);Synchronize(&p);assert(!p.known.contains(92560));p.known.insert(30413);Synchronize(&p);assert(p.known.contains(92560));
 for(auto[id,count]:chosen){p.auras.erase(id);Synchronize(&p);expect(p);}
 Load(&p);p.session.processor.Flush(collection());expect(p);assert(p.known.contains(92560));
 Player restored;restored.slots=p.slots;restored.known.insert(30413);Load(&restored);restored.session.processor.Flush(collection());expect(restored);assert(restored.known.contains(92560));
 p.slots.fill(0);Load(&p);p.session.processor.Flush(collection());assert(p.auras.empty()&&!p.known.contains(92560));
 selected(p);Load(&p);p.session.processor.Flush(collection());expect(p);Load(&p);p.session.processor.Flush(nullptr);assert(p.CustomData.state.Known.empty()&&p.auras.empty()&&!p.known.contains(92560));assert(p.known.contains(2842)&&p.known.contains(56641)&&p.known.contains(30413));
 selected(p);Load(&p);p.session.processor.Flush(collection());expect(p);p.investment=false;Synchronize(&p);assert(p.auras.empty()&&!p.known.contains(92560));p.investment=true;Synchronize(&p);expect(p);
 Player wrongGuid;selected(wrongGuid);Load(&wrongGuid);++wrongGuid.guid;wrongGuid.session.processor.Flush(collection());assert(!wrongGuid.CustomData.state.Loaded&&wrongGuid.auras.empty()&&wrongGuid.sharedCalls==0);
 Player wrongGeneration;selected(wrongGeneration);Load(&wrongGeneration);++wrongGeneration.CustomData.state.Generation;wrongGeneration.session.processor.Flush(collection());assert(!wrongGeneration.CustomData.state.Loaded&&wrongGeneration.auras.empty()&&wrongGeneration.sharedCalls==0);
 Player switchedOwner;Load(&switchedOwner);switchedOwner.session.owner=nullptr;switchedOwner.session.processor.Flush(collection());assert(!switchedOwner.CustomData.state.Loaded);
 Player independentItem;independentItem.auras[977713].item=true;Load(&independentItem);independentItem.session.processor.Flush(nullptr);assert(independentItem.auras.contains(977713)&&independentItem.CustomData.state.Applied.empty());
 Player other;other.area=false;Load(&other);assert(!other.session.processor.callback&&!other.CustomData.state.Busy&&other.sharedCalls==0);
}
