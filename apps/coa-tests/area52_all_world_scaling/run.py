from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 s=(ROOT/'modules/mod-destiny-weaver/src/destiny_weaver_scaling.cpp').read_text()
 a=s.index('        for (uint32 mapId = 0;');b=s.index('\n\n',a);loop=s[a:b]
 code="""#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;
struct MapEntry{uint32 MapID,type;bool IsWorldMap()const{return type==0;}};
struct Store{std::map<uint32,MapEntry> rows;uint32 GetNumRows(){return rows.empty()?0:rows.rbegin()->first+1;}MapEntry const* LookupEntry(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}sMapStore;
struct Scope{std::set<uint32> WorldMaps;};
void publish(Scope* scope){"""+loop+"""}
int main(){Scope cold;publish(&cold);assert(cold.WorldMaps.empty());for(uint32 id:{0,1,530,571,609,9999})sMapStore.rows.emplace(id,MapEntry{id,0});for(uint32 type:{1,2,3,4})sMapStore.rows.emplace(100+type,MapEntry{100+type,type});Scope ready;publish(&ready);assert((ready.WorldMaps==std::set<uint32>{0,1,530,571,609,9999}));publish(&ready);assert(ready.WorldMaps.size()==6);sMapStore.rows.emplace(10001,MapEntry{10001,0});Scope reload;publish(&reload);assert(reload.WorldMaps.count(10001));}
"""
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native map-classification loop: cold store, loaded store, future maps, sparse IDs, instance exclusions and repeated publication')
if __name__=='__main__':main()
