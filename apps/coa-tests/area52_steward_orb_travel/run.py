from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();a=s.index('    void Launch(Unit* owner)');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
rows=json.loads(Path(__file__).with_name('orb-travel-records.json').read_text());init=''.join(f'manager.infos[{k}]={{{v["duration"][1]}}};' for k,v in rows.items() if k!='debuff')
code=r'''
#include "AscensionSummonedEffects.h"
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;using namespace AscensionSummonedEffects;
constexpr int POINT_OUT=1,FORCED_MOVEMENT_RUN=1;
struct Position{float x=0;};struct SpellInfo{int duration;int GetMaxDuration()const{return duration;}};struct Manager{std::map<uint32,SpellInfo> infos;SpellInfo const* GetSpellInfo(uint32 id){auto i=infos.find(id);return i==infos.end()?nullptr:&i->second;}}manager;Manager* sSpellMgr=&manager;
struct Unit{float orientation=2;float GetOrientation(){return orientation;}};
struct MotionMaster{int moves=0;float x=0,speed=0;void MovePoint(int id,Position p,int,float v,bool generatePath){assert(id==POINT_OUT&&!generatePath);++moves;x=p.x;speed=v;}};
struct Creature{float orientation=0,collisionLimit=35,requested=0;bool gravity=false;MotionMaster motion;void SetOrientation(float v){orientation=v;}void SetDisableGravity(bool v){gravity=v;}Position GetFirstCollisionPosition(float yards,float angle){assert(angle==0);requested=yards;return {std::min(yards,collisionLimit)};}MotionMaster* GetMotionMaster(){return &motion;}};
struct AI{Creature* me;Summon const* row;float velocity=0;Position destination{};
@LAUNCH@
};
int main(){@INIT@ for(uint32 id:{955032u,955036u,955037u,955038u,955039u,955040u,955041u}){auto* row=Find(id,840040,false);assert(row&&row->Path==Motion::Forward&&row->Yards==35&&row->Extra==955054&&!SlowsOnHit(row->Creature));Creature orb;Unit owner;AI ai{&orb,row};ai.Launch(&owner);int duration=std::min(manager.infos.at(row->Helper).duration,manager.infos.at(id).duration);assert(duration>0&&orb.requested==35&&orb.motion.x==35&&orb.gravity&&orb.orientation==owner.orientation);assert(std::abs(orb.motion.speed-35000.f/duration)<.0001f);orb.collisionLimit=12;ai.Launch(&owner);assert(orb.motion.x==12&&orb.requested==35);int old=orb.motion.moves;manager.infos[row->Helper].duration=0;manager.infos[id].duration=0;ai.Launch(&owner);assert(orb.motion.moves==old);}}
'''.replace('@LAUNCH@',s[a:b]).replace('@INIT@',init)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS7 actual ArcaneOrb production rows through native Launch:35yard forward collision query, owner orientation, gravity, min helper/summon duration speed, shortened collision destination and invalidduration guard; ArcaneOrb not FireOrb slowdown. Collision geometry API adapter; map pathfinding not reimplemented.')
