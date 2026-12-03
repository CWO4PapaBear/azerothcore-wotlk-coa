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
PreparedQueryResult collection(){auto r=std::make_shared<Result>();for(uint32 id:{81182u,918094u,918427u,931124u,931234u,965303u,979723u,979750u,980046u})r->rows.push_back({id});r->rows.push_back({999});return r;}
void selected(Player& p){unsigned slot=0;for(auto [id,count]:std::array<std::pair<uint32,uint32>,9>{{{81182,1},{918094,3},{918427,3},{931124,3},{931234,1},{965303,1},{979723,3},{979750,1},{980046,1}}})for(unsigned n=0;n<count;++n)p.slots[slot++]=id;}
int main(){auto rows=collection();for(auto const& row:rows->rows)if(row.value!=999)Data.BySpell[row.value]=0;
 Player p;selected(p);p.auras[918427].count=1;Load(&p);assert(p.sharedCalls==0);assert(!p.CustomData.state.Loaded&&p.CustomData.state.Busy&&!p.auras.contains(980046));Load(&p);assert(p.session.processor.queued==1);p.session.processor.Flush(collection());assert(p.CustomData.state.Loaded&&!p.CustomData.state.Busy&&p.CustomData.state.Known.size()==9);assert(p.sharedCalls==1);assert(p.auras.size()==9&&p.auras[918427].count==3&&p.auras[979750].count==1);
 p.auras.erase(980046);p.slots.fill(0);p.slots[0]=979750;Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[979750].count==1);Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[979750].count==1);
 Load(&p);p.session.processor.Flush(nullptr);assert(p.CustomData.state.Loaded&&p.CustomData.state.Known.empty()&&p.auras.empty());selected(p);Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==9);
 Player wrongGuid;selected(wrongGuid);Load(&wrongGuid);++wrongGuid.guid;wrongGuid.session.processor.Flush(collection());assert(!wrongGuid.CustomData.state.Loaded&&wrongGuid.auras.empty()&&wrongGuid.sharedCalls==0);
 Player wrongGeneration;selected(wrongGeneration);Load(&wrongGeneration);++wrongGeneration.CustomData.state.Generation;wrongGeneration.session.processor.Flush(collection());assert(!wrongGeneration.CustomData.state.Loaded&&wrongGeneration.auras.empty()&&wrongGeneration.sharedCalls==0);
 Player switchedOwner;Load(&switchedOwner);switchedOwner.session.owner=nullptr;switchedOwner.session.processor.Flush(collection());assert(!switchedOwner.CustomData.state.Loaded);
 Player independentItem;independentItem.auras[980046].item=true;Load(&independentItem);independentItem.session.processor.Flush(nullptr);assert(independentItem.auras.contains(980046)&&independentItem.CustomData.state.Applied.empty());
 Player other;other.area=false;Load(&other);assert(!other.session.processor.callback&&!other.CustomData.state.Busy&&other.sharedCalls==0);
}
