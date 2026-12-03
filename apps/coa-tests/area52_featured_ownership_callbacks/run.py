from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/coa/Area52BuildService.cpp').read_text()
code=r"""
#include "Area52FeaturedOwnership.h"
#include <array>
#include <vector>
#include <span>
#include <memory>
#include <string>
#include <functional>
#include <cassert>
using uint8=unsigned char;using uint16=unsigned short;using uint32=unsigned;using uint64=unsigned long long;
using namespace Area52Build;
constexpr unsigned FeaturedDraftCategory=8,Create=1,Save=2,SEC_GAMEMASTER=2;
constexpr int CHAR_SEL_A52_BUILD=1,CHAR_SEL_A52_BUILD_COUNT=2;
struct Entry {std::string Id,Author,Description,Name;unsigned Category=8,Class=10,Upvotes=0,Flags=0,NeedsRepairs=0,archetype=82;uint64 Created=1,Updated=100;};
Entry incoming,previous,saved;unsigned committed=0;std::string error;
struct WorldPacket {unsigned opcode=Save;unsigned GetOpcode()const{return opcode;}uint8 const* contents()const {return nullptr;}std::size_t size()const{return 0;}};
bool Decode(std::span<uint8 const>,Entry& e){e=incoming;return true;}
bool CanSaveDraftAssignment(Entry const& e,bool gm){return e.Category!=8||gm;}
char const* Validate(Entry const&){return nullptr;}
unsigned DraftArchetype(Entry const& e){return e.archetype;}
bool Id(std::string const&s,uint64& id){if(s.empty())return false;id=std::stoull(s);return id!=0;}
std::vector<uint8> Encode(Entry const&){return {};}
std::string Hex(std::vector<uint8> const&){return "wire";}
namespace Acore::Crypto {struct SHA256 {static std::array<uint8,32> GetDigestOf(std::string const&){return {};}};}
struct SessionState{bool Busy=true,Active=true;};
struct Field {uint64 n=0;template<class T>T Get(){return T(n);}};
struct Rows{std::array<Field,5> f;Field* Fetch(){return f.data();}};
using PreparedQueryResult=std::shared_ptr<Rows>;
bool ReadRecord(Field*,Entry&e){e=previous;return true;}
struct Statement {std::array<uint64,3> bindings{};template<class T>void SetData(unsigned i,T x){bindings.at(i)=x;}};
struct Query {std::function<void(PreparedQueryResult)> callback;Query WithPreparedCallback(std::function<void(PreparedQueryResult)> c){callback=c;return *this;}};
struct Database {Statement s;Statement* GetPreparedStatement(int){s={};return &s;}Query AsyncQuery(Statement*){return {};}} CharacterDatabase;
struct Processor {std::function<void(PreparedQueryResult)> cb;void AddCallback(Query q){cb=q.callback;}};
struct Player {std::string GetName(){return "GM";}};
struct WorldSession {unsigned account=123,security=SEC_GAMEMASTER;bool current=true;Processor p;Player player;unsigned GetSecurity(){return security;}unsigned GetAccountId(){return account;}Player* GetPlayer(){return &player;}Processor& GetQueryProcessor(){return p;}};
bool Current(WorldSession*s,std::shared_ptr<SessionState>st){return s->current&&st->Active;}
void PublishResult(WorldSession*,unsigned,char const*e,Entry const&){error=e;}
void Commit(WorldSession*,std::shared_ptr<SessionState>,unsigned,Entry e,uint64,uint32,bool=true,uint32=0){saved=e;++committed;}
bool CatalogSelectionChanged(std::string const&,std::string const&){return false;}
"""
code+=s[s.index('void Publish('):s.index('void DeleteResult(')]
code+=r"""
int main(){WorldSession session;auto state=std::make_shared<SessionState>();WorldPacket packet;
auto row=std::make_shared<Rows>();row->f[0].n=0;row->f[1].n=3;row->f[3].n=1;row->f[4].n=82;
previous.Id="10";previous.Author="Original";incoming=previous;
auto run=[&](){error.clear();committed=0;session.p.cb={};Publish(&session,state,packet);if(session.p.cb)session.p.cb(row);};
run();assert(committed==1&&saved.Author=="Original");
session.account=456;incoming.Description="###AREA52_FEATURED_AUTHOR\nTeam";run();assert(committed==1&&saved.Author=="Team");
session.security=0;run();assert(!committed&&error=="PUBLISH_BUILD_NO_PERMISSION");session.security=SEC_GAMEMASTER;
incoming.Updated=99;run();assert(!committed);incoming.Updated=100;
incoming.archetype=86;run();assert(!committed);incoming.archetype=82;
incoming.Category=1;run();assert(!committed);incoming.Category=8;
incoming.Description="###AREA52_FEATURED_AUTHOR\n|Hbad";run();assert(!committed&&error=="PUBLISH_BUILD_INVALID_AUTHOR");
incoming.Description="";row->f[0].n=123;run();assert(committed);
row->f[4].n=0;run();assert(!committed);row->f[4].n=82;
previous.Category=1;incoming.Category=8;session.account=123;run();assert(!committed);
incoming.Category=1;incoming.Author="Forgery";incoming.Description="";run();assert(committed&&saved.Author=="Original");
session.account=456;run();assert(!committed);
row->f[0].n=0;previous.Category=incoming.Category=8;session.current=false;run();assert(!committed);session.current=true;
packet.opcode=Create;incoming.Id="";incoming.Description="###AREA52_FEATURED_AUTHOR\nTeam";
row->f[0].n=16;row->f[1].n=0;row->f[2].n=1;run();assert(!committed&&error=="PUBLISH_BUILD_ALREADY_EXISTS");
assert(CharacterDatabase.s.bindings[1]==82&&CharacterDatabase.s.bindings[2]==0);
row->f[2].n=0;run();assert(committed&&saved.Author=="Team");
}
"""
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'callback.cpp';p.write_text(code);binary=Path(d)/'callback'
 subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p),'-o',str(binary)],check=True)
 subprocess.run([str(binary)],check=True)
print('PASS actual Publish function and asynchronous callback: authorization, credit, category, stale revision/session and duplicate checks')
