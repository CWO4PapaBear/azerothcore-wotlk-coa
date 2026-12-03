from pathlib import Path
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
source=(root/'src/server/coa/Area52BuildService.cpp').read_text()
def function(name,next_name):
    return source[source.index('void '+name+'('):source.index('void '+next_name+'(')]
code=r'''
#include <cassert>
#include <cstdint>
#include <functional>
#include <memory>
#include <string>
#include <string_view>
#include <vector>
#include <deque>
#include <mutex>
using uint16=std::uint16_t;using uint32=std::uint32_t;using uint64=std::uint64_t;
using uint8=std::uint8_t;
constexpr uint16 Save=10;
constexpr unsigned FeaturedDraftCategory=8;
constexpr int CHAR_SEL_A52_BUILD_PUBLIC=1;
constexpr int CHAR_SEL_A52_BUILD_LIST=2;
struct Entry{std::string Id;unsigned Category=8;};
struct Field{};
struct Rows{Field f;Field* Fetch(){return &f;}bool NextRow(){return false;}};
using PreparedQueryResult=std::shared_ptr<Rows>;
unsigned selectedCategory=8;bool decode=true;
bool ReadRecord(Field*,Entry& e){e.Category=selectedCategory;return decode;}
struct WorldPacket{std::vector<uint32> words;std::vector<std::string> strings;unsigned opcode;WorldPacket(unsigned op,unsigned):opcode(op){}
void append(uint8 const*,std::size_t){}
WorldPacket& operator<<(uint32 n){words.push_back(n);return *this;}
WorldPacket& operator<<(char const* s){strings.push_back(s);return *this;}
template<class T>WorldPacket& operator<<(T const&){return *this;}};
struct SessionState{bool Busy=true;bool Active=true;std::deque<WorldPacket> Responses;};
std::mutex StateLock;
std::vector<uint8> Encode(Entry const&){return {1};}
void Append(WorldPacket&,Entry const&){}
struct Prepared{template<class T>void SetData(unsigned,T){}};
struct Query{std::function<void(PreparedQueryResult)> callback;
Query WithPreparedCallback(std::function<void(PreparedQueryResult)> c){callback=c;return *this;}};
struct DB{Prepared p;Prepared* GetPreparedStatement(int){return &p;}Query AsyncQuery(Prepared*){return {};}} CharacterDatabase;
struct Processor{std::function<void(PreparedQueryResult)> pending;void AddCallback(Query q){pending=q.callback;}};
struct WorldSession{Processor processor;std::vector<unsigned> events;bool current=true;
unsigned GetAccountId(){return 1;}Processor& GetQueryProcessor(){return processor;}
void SendPacket(WorldPacket const* p){if(p->opcode==0x676){assert((p->words==std::vector<uint32>{1999800,3,0,0}));assert((p->strings==std::vector<std::string>{"AREA52_FEATURED_SERVER_OWNED","1"}));}events.push_back(p->opcode);}};
bool Current(WorldSession* s,std::shared_ptr<SessionState> state){return s->current&&state->Active;}
void SendArea52CreationPreview(WorldSession* s,bool sceneOnly=false){assert(sceneOnly);s->events.push_back(0x676);}
'''
code+=function('SendFeaturedOwnershipCapability','PublishResult')+function('PublishResult','SendOwned')+function('Browse','GetBuild')+function('GetBuild','Commit')
code+=r'''
int main(){WorldSession session;auto state=std::make_shared<SessionState>();
for(bool empty:{false,true}){session.events.clear();state->Responses.clear();Browse(&session,state,8);
assert(session.events.empty());session.processor.pending(empty?nullptr:std::make_shared<Rows>());
assert((session.events==std::vector<unsigned>{0x676,0x676}));assert(state->Responses.size()==1);}
session.events.clear();Browse(&session,state,1);session.processor.pending(std::make_shared<Rows>());assert((session.events==std::vector<unsigned>{0x676}));
session.events.clear();Browse(&session,state,8);session.current=false;session.processor.pending(std::make_shared<Rows>());
assert(session.events.empty());session.current=true;
for(unsigned pass=0;pass<3;++pass){
 session.events.clear();GetBuild(&session,state,86);assert(session.events.empty());
 session.processor.pending(std::make_shared<Rows>());
 assert((session.events==std::vector<unsigned>{0x676,0x676,0x631}));
}
for(unsigned category:{0u,1u,7u}){selectedCategory=category;session.events.clear();GetBuild(&session,state,86);
 session.processor.pending(std::make_shared<Rows>());assert((session.events==std::vector<unsigned>{0x631}));}
selectedCategory=8;session.events.clear();GetBuild(&session,state,86);session.current=false;
session.processor.pending(std::make_shared<Rows>());assert(session.events.empty());session.current=true;
for(bool missing:{false,true}){session.events.clear();decode=missing;GetBuild(&session,state,86);
session.processor.pending(missing?nullptr:std::make_shared<Rows>());assert((session.events==std::vector<unsigned>{0x631}));}decode=true;
Entry entry;entry.Category=8;session.events.clear();PublishResult(&session,Save,"PUBLISH_BUILD_OK",entry);
assert((session.events==std::vector<unsigned>{0x676,0x676,11}));
session.events.clear();PublishResult(&session,Save,"PUBLISH_BUILD_UNKNOWN",entry);
assert((session.events==std::vector<unsigned>{11}));
entry.Category=1;session.events.clear();PublishResult(&session,Save,"PUBLISH_BUILD_OK",entry);
assert((session.events==std::vector<unsigned>{11}));
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(code)
    subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual build response callbacks replay scenes before editor response, repeated world/reset requests, stale session, missing/invalid build, ordinary categories and save success/failure')
