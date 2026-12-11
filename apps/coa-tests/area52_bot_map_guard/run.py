from pathlib import Path
import subprocess,tempfile
MODULE=Path(__file__).resolve().parents[3]/'docs/coa/releases/area52-bot-travel-20261204/playerbots-overlay'
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;depth=1
 while depth:depth+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 s=(MODULE/'src/Mgr/Travel/TravelMgr.cpp').read_text()
 code="""#include <cassert>
#include <cstdint>
#include <map>
using uint32=uint32_t;constexpr float INVALID_HEIGHT=-100000.f;
struct MapEntry{bool instanced;bool Instanceable()const{return instanced;}};
struct Map{float GetHeight(float,float,float){return 42;}};
struct Store{std::map<uint32,MapEntry> entries;MapEntry const* LookupEntry(uint32 id){auto i=entries.find(id);return i==entries.end()?nullptr:&i->second;}}sMapStore;
struct Manager{Map map;unsigned calls=0,lastInstance=0;bool loaded=true;Map* FindMap(uint32,uint32 instance){++calls;lastInstance=instance;return loaded?&map:nullptr;}}manager;auto sMapMgr=&manager;
struct WorldPosition{uint32 id=0xffffffff;uint32 GetMapId(){return id;}MapEntry const* getMapEntry(){return sMapStore.LookupEntry(id);}uint32 getInstanceId(){return 7;}float GetPositionX(){return 1;}float GetPositionY(){return 2;}float GetPositionZ(){return 3;}Map* getMap();float getHeight();};
"""+extract(s,'Map* WorldPosition::getMap()')+'\n'+extract(s,'float WorldPosition::getHeight()')+"""
int main(){WorldPosition p;assert(p.getMap()==nullptr);assert(manager.calls==0);assert(p.getHeight()==INVALID_HEIGHT);p.id=500;assert(p.getMap()==nullptr);sMapStore.entries.emplace(0,MapEntry{false});p.id=0;assert(p.getMap()==&manager.map&&manager.lastInstance==0);assert(p.getHeight()==42);sMapStore.entries.emplace(33,MapEntry{true});p.id=33;assert(p.getMap()==&manager.map&&manager.lastInstance==7);manager.loaded=false;assert(p.getMap()==nullptr&&p.getHeight()==INVALID_HEIGHT);}
"""
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-O2','-fsanitize=undefined','-fno-sanitize-recover=all',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS extracted native getMap/getHeight: unset and unknown maps, valid continent and instance, unloaded map, invalid-height sentinel')
if __name__=='__main__':main()
