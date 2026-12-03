from pathlib import Path
import subprocess
import tempfile

repo = Path(__file__).resolve().parents[3]
source = r'''
#include "Area52FeaturedAssignments.h"
#include <cassert>
int main()
{
    using namespace Area52Build;
    std::string result;
    assert(AppendFeaturedAssignment(result, 86, false, ""));
    assert(result.starts_with("86,0,0,"));
    auto const original = result;
    assert(!AppendFeaturedAssignment(result, 86, true, "###AREA52_FEATURED_VANITY\n1:1,2"));
    assert(result == original);
    result.clear();
    assert(AppendFeaturedAssignment(result, 86, true,
        "###AREA52_FEATURED_VANITY\n1:1,2,3,4,5,6,7,8,9,10,11,12,13,14"));
    assert(result.starts_with("86,1,1,1,2,3,4,5,6,7,8,9,10,11,12,13,14,"));
    assert(!AppendFeaturedAssignment(result, 0, true, ""));
    assert(!AppendFeaturedAssignment(result, 257, true, ""));
}
'''
with tempfile.TemporaryDirectory() as directory:
    directory = Path(directory)
    (directory / 'test.cpp').write_text(source)
    subprocess.run(['g++', '-std=c++20', '-I', str(repo / 'src/server/coa'), str(directory / 'test.cpp'), '-o', str(directory / 'test')], check=True)
    subprocess.run([str(directory / 'test')], check=True)
print('PASS bounded Featured assignment serialization, explicit/default distinction, malformed metadata rejection')

from pathlib import Path
import ast
import subprocess
import tempfile

repo=Path(__file__).resolve().parents[3]
tree=ast.parse((repo/'apps/coa-tests/area52_creation_preview/integration_test.py').read_text())
common=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='common' for t in n.targets))
common=common.replace(' WorldPacket& operator<<(uint32 v)', ' WorldPacket& operator<<(std::string const& v){bytes.insert(bytes.end(),v.begin(),v.end());bytes.push_back(0);return *this;}\n WorldPacket& operator<<(char const* v){return *this << std::string(v);}\n WorldPacket& operator<<(uint32 v)')
test=r'''
#include "Area52CreationPreview.cpp"
#include <cassert>
#include <iostream>
std::string wire(std::string description){Area52Build::Entry e;e.Category=8;e.Description=description;
 std::string hex;for(auto b:Area52Build::Encode(e)){hex+="0123456789abcdef"[b>>4];hex+="0123456789abcdef"[b&15];}return hex;}
std::string snapshot(WorldSession const& session){
 for(auto const& p:session.sent)if(p.opcode==0x676){
  std::string name(reinterpret_cast<char const*>(p.bytes.data()+16));
  if(name=="AREA52_FEATURED_ASSIGNMENTS")return std::string(reinterpret_cast<char const*>(p.bytes.data()+17+name.size()));
 }return {};
}
int main(){WorldSession session;
 config.enabled=false;SendArea52CreationPreview(&session);assert(session.sent.empty()&&CharacterDatabase.queries==0);
 config.enabled=true;session.bot=true;SendArea52CreationPreview(&session);assert(CharacterDatabase.queries==0);
 session.bot=false;config.mode=1;SendArea52CreationPreview(&session);assert(CharacterDatabase.queries==0);config.mode=0;
 CharacterDatabase.rows={{{Field{86,{}},Field{0,wire("")}}}};
 SendArea52CreationPreview(&session);
 auto ready=snapshot(session);assert(ready.starts_with("1:")&&ready.find(";86,1,0,")!=std::string::npos);
 assert(session.sent.size()==1177);
 session.sent.clear();SendArea52CreationPreview(&session,true);assert(session.sent.size()==57&&snapshot(session)==ready);
 CharacterDatabase.rows.clear();session.sent.clear();SendArea52CreationPreview(&session,true);
 assert(snapshot(session).find(";86,0,0,")!=std::string::npos);
 CharacterDatabase.rows={{{Field{86,{}},Field{0,wire("###AREA52_FEATURED_VANITY\n1:1,2")}}}};
 session.sent.clear();SendArea52CreationPreview(&session);assert(session.sent.empty());
 assert(CharacterDatabase.query.find("b.archived=0")!=std::string::npos);
 assert(CharacterDatabase.query.find("r.revision=a.revision")!=std::string::npos);
 assert(CharacterDatabase.query.find("area52_build_featured")!=std::string::npos);
 std::cout<<"PASS production sender: cold gates, canonical saved membership, defaults, refresh, complete packet layout, malformed no-partial-send\n";
}
'''
with tempfile.TemporaryDirectory() as directory:
    directory=Path(directory)
    (directory/'stub.h').write_text(common)
    for name in ('Config.h','DatabaseEnv.h','QueryResult.h','Field.h','Log.h','WorldPacket.h','WorldSession.h'):
        (directory/name).write_text('#include "stub.h"\n')
    (directory/'test.cpp').write_text(test)
    subprocess.run(['g++','-std=c++20','-O2','-Wall','-Wextra','-Werror','-I',str(directory),'-I',str(repo/'src/server/coa'),str(directory/'test.cpp'),'-o',str(directory/'test')],check=True)
    subprocess.run([str(directory/'test')],check=True)
