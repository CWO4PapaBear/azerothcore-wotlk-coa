struct Player;
struct Field{uint32 value=0;template<class T>T Get(){return T(value);}};
struct Result{std::vector<Field> rows;std::size_t index=0;Field* Fetch(){return &rows[index];}bool NextRow(){return ++index<rows.size();}};
using PreparedQueryResult=std::shared_ptr<Result>;
struct QueryProcessor{std::function<void(PreparedQueryResult)> callback;unsigned queued=0;void AddCallback(std::function<void(PreparedQueryResult)> f){callback=f;++queued;}void Flush(PreparedQueryResult r){auto f=callback;callback={};assert(f);f(r);}};
struct WorldSession{bool bot=false;bool IsBot()const{return bot;}Player* owner=nullptr;QueryProcessor processor;uint32 GetAccountId(){return 1;}Player* GetPlayer(){return owner;}QueryProcessor& GetQueryProcessor(){return processor;}};
constexpr int CHAR_SEL_FREEPICK_MYSTIC_COLLECTION=1;
struct Statement{void SetData(int,uint32){}};
struct Pending{template<class F>std::function<void(PreparedQueryResult)> WithPreparedCallback(F f){return f;}};
struct Database{Statement statement;Statement* GetPreparedStatement(int){return &statement;}Pending AsyncQuery(Statement*){return {};}}CharacterDatabase;
@BASE@
std::set<uint32> LastKnown;void AddTestAccess(Player*,std::set<uint32>&){}void SendKnown(Player*,State const&state){LastKnown=state.Known;}
@BASE_SNAPSHOT@
@LOAD@
PreparedQueryResult collection(){auto r=std::make_shared<Result>();for(uint32 id:{414023u,914113u,934455u,953221u,913958u,926174u,975907u,954044u,979113u})r->rows.push_back({id});r->rows.push_back({999});return r;}
void selected(Player& p){unsigned slot=0;for(auto [id,count]:std::array<std::pair<uint32,uint32>,9>{{{414023,1},{914113,3},{934455,3},{953221,3},{913958,1},{926174,1},{975907,3},{954044,1},{979113,1}}})for(unsigned n=0;n<count;++n)p.slots[slot++]=id;}
int main(){
 Player large;selected(large);auto&largeState=large.CustomData.state;
 for(auto slot:large.slots)if(slot)largeState.Known.insert(slot);
 for(unsigned id=100000;id<100129;++id)largeState.Known.insert(id);
 auto authoritative=largeState.Known;InitialKnown(&large,largeState);
 assert(largeState.Known==authoritative&&largeState.CollectionDeferred&&largeState.CollectionFallbackMs==20000&&LastKnown.size()==9);
 Player bot;bot.session.bot=true;bot.CustomData.state.Known=authoritative;InitialKnown(&bot,bot.CustomData.state);
 assert(bot.CustomData.state.Known==authoritative&&!bot.CustomData.state.CollectionDeferred&&LastKnown==authoritative);
 auto rows=collection();for(auto const& row:rows->rows)if(row.value!=999)Data.BySpell[row.value]=0;
 for(int pass=0;pass<2;++pass){
 Player user;selected(user);auto& state=user.CustomData.state;
 RestoreArea52MysticSpellsForLogin(&user,collection());assert(state.LoginSnapshot&&!state.Loaded&&state.Known.size()==9);
 user.known.insert(954052);FinishMysticLogin(&user);FinishMysticLogin(&user);
 assert(state.Loaded&&!state.LoginSnapshot&&!user.session.processor.queued&&user.sharedCalls==1);
 assert(user.known.contains(954052));
 user.known.erase(56641);Synchronize(&user);assert(!user.known.contains(954052));
 user.known.insert(56641);Synchronize(&user);assert(user.known.contains(954052));
 }
 Player stale;selected(stale);stale.known.insert(954052);
 RestoreArea52MysticSpellsForLogin(&stale,nullptr);
 FinishMysticLogin(&stale);assert(!stale.known.contains(954052)&&!stale.session.processor.queued);
 Player p;selected(p);p.auras[934455].count=1;Load(&p);assert(p.sharedCalls==0);assert(!p.CustomData.state.Loaded&&p.CustomData.state.Busy&&!p.auras.contains(979113));Load(&p);assert(p.session.processor.queued==1);p.session.processor.Flush(collection());assert(p.CustomData.state.Loaded&&!p.CustomData.state.Busy&&p.CustomData.state.Known.size()==9);assert(p.sharedCalls==1);assert(p.known.contains(979114));for(unsigned id:{954052u,954475u,954476u,954477u,954478u,954479u,954480u,954481u})assert(p.known.contains(id));assert(p.auras.size()==9&&p.auras[934455].count==3&&p.auras[954044].count==1);
 assert(!p.known.contains(984674)&&p.replacements[3034]==0);p.known.insert(3034);Synchronize(&p);assert(p.known.contains(984674)&&p.replacements[3034]==0);p.known.erase(3034);Synchronize(&p);assert(!p.known.contains(984674)&&p.replacements[3034]==0);p.known.insert(3034);Load(&p);p.session.processor.Flush(collection());assert(p.known.contains(984674)&&p.replacements[3034]==0);
 p.auras.erase(979113);p.slots.fill(0);p.slots[0]=954044;Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[954044].count==1);assert(!p.known.contains(979114));Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==1&&p.auras[954044].count==1);assert(!p.known.contains(979114));
 Load(&p);p.session.processor.Flush(nullptr);assert(p.CustomData.state.Loaded&&p.CustomData.state.Known.empty()&&p.auras.empty());assert(!p.known.contains(954052)&&!p.known.contains(954481)&&!p.known.contains(984674)&&p.replacements[3034]==0&&p.known.contains(3034));assert(p.known.contains(2842)&&p.known.contains(56641));selected(p);Load(&p);p.session.processor.Flush(collection());assert(p.auras.size()==9);
 Player wrongGuid;selected(wrongGuid);Load(&wrongGuid);++wrongGuid.guid;wrongGuid.session.processor.Flush(collection());assert(!wrongGuid.CustomData.state.Loaded&&wrongGuid.auras.empty()&&wrongGuid.sharedCalls==0);
 Player wrongGeneration;selected(wrongGeneration);Load(&wrongGeneration);++wrongGeneration.CustomData.state.Generation;wrongGeneration.session.processor.Flush(collection());assert(!wrongGeneration.CustomData.state.Loaded&&wrongGeneration.auras.empty()&&wrongGeneration.sharedCalls==0);
 Player switchedOwner;Load(&switchedOwner);switchedOwner.session.owner=nullptr;switchedOwner.session.processor.Flush(collection());assert(!switchedOwner.CustomData.state.Loaded);
 Player independentItem;independentItem.auras[979113].item=true;Load(&independentItem);independentItem.session.processor.Flush(nullptr);assert(independentItem.auras.contains(979113)&&independentItem.CustomData.state.Applied.empty());
 Player other;other.area=false;Load(&other);assert(!other.session.processor.callback&&!other.CustomData.state.Busy&&other.sharedCalls==0);
}
