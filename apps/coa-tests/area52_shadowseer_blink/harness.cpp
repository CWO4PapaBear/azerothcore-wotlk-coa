#include <cassert>
#include <initializer_list>
#include <cmath>
#include <cstdint>
using uint8=std::uint8_t;using uint32=std::uint32_t;
constexpr int TARGET_DEST_CASTER_FRONT_LEAP=1,MOVEMENTFLAG_FALLING=1;constexpr float GROUND_HEIGHT_TOLERANCE=.05f;
struct Position{float x=0,y=0,z=10,o=0;void Relocate(float a,float b,float c,float d){x=a;y=b;z=c;o=d;}float GetPositionX()const{return x;}float GetPositionY()const{return y;}float GetPositionZ()const{return z;}float GetOrientation()const{return o;}};
struct SpellDestination:Position{SpellDestination()=default;SpellDestination(Position p){x=p.x;y=p.y;z=p.z;o=p.o;}};
struct Tree{float wall=10000;bool GetObjectHitPos(float x,float,float,float endX,float endY,float endZ,float& outX,float& outY,float& outZ,float){if(x<wall&&endX>=wall){outX=wall;outY=endY;outZ=endZ;return true;}return false;}bool GetObjectHitPos(uint32,float x,float y,float z,float a,float b,float c,float& ox,float& oy,float& oz,float d){return GetObjectHitPos(x,y,z,a,b,c,ox,oy,oz,d);}};
struct Collision{Tree fixed,dynamic;Tree& GetStaticTree(){return fixed;}Tree& GetDynamicTree(){return dynamic;}};
struct Map{Collision collision;float GetHeight(uint32,float,float,float,bool=true,float=0){return 10;}bool IsInWater(uint32,float,float,float,float){return false;}Collision& GetMapCollisionData(){return collision;}};
struct Unit{Map map;Position pos;bool falling=false;Map* GetMap(){return &map;}uint32 GetPhaseMask(){return 1;}float GetCollisionHeight(){return 2;}void GetPosition(float& x,float& y,float& z,float& o){x=pos.x;y=pos.y;z=pos.z;o=pos.o;}bool IsInWater(){return false;}bool HasUnitMovementFlag(int){return falling;}};
struct SpellInfo{struct Effect{float CalcRadius(Unit*)const{return 20;}}Effects[3];};
struct Spell{Unit* m_caster;SpellInfo const* m_spellInfo;SpellDestination Select(){int effIndex=0;SpellDestination dest;switch(TARGET_DEST_CASTER_FRONT_LEAP){@LEAP@default:break;}return dest;}};
int main(){SpellInfo info;Unit u;Spell spell{&u,&info};auto d=spell.Select();assert(std::fabs(d.x-20)<.001&&d.z==10);u.pos.o=1.57079632679f;d=spell.Select();assert(std::fabs(d.y-20)<.001&&std::fabs(d.x)<.001);u.pos.o=0;
 for(bool dynamic:{false,true}){u.map.collision={};(dynamic?u.map.collision.dynamic:u.map.collision.fixed).wall=10;d=spell.Select();assert(std::fabs(d.x-9.4f)<.001&&d.z==10);}
 u.map.collision={};u.map.collision.fixed.wall=.3f;d=spell.Select();assert(d.x==0&&d.y==0&&d.z==10);
 u.map.collision={};u.falling=true;u.pos.z=50;d=spell.Select();assert(d.x==20&&d.z==50);u.map.collision.dynamic.wall=10;d=spell.Select();assert(std::fabs(d.x-9.4f)<.001&&d.z==50);
}
