
#include <cassert>
using int32=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT=1,DYNAMIC_OBJECT_FARSIGHT_FOCUS=2;
namespace HighGuid{constexpr int DynamicObject=1;}
struct Map{template<int>unsigned GenerateLowGuid(){return 123;}};
struct Unit{bool player=true,world=true,old=false;int removed=0;Map map;bool IsPlayer(){return player;}bool IsInWorld(){return world;}bool RemoveDynObject(unsigned id){assert(id==6196);++removed;return old;}Map*GetMap(){return &map;}};
struct SpellInfo{unsigned Id=6196;struct Effect{float CalcRadius()const{return 10;}}Effects[3];int GetDuration()const{return 60000;}};
struct DynamicObject{static inline int created=0,destroyed=0,duration=0,views=0;static inline bool success=true,update=false;~DynamicObject(){++destroyed;}bool CreateDynamicObject(unsigned id,Unit*,unsigned spell,int dest,float radius,int type){assert(id==123&&spell==6196&&dest==42&&radius==10&&type==2);++created;return success;}void SetDuration(int n){duration=n;}void SetCasterViewpoint(bool flag){update=flag;++views;delete this;}};
struct Spell{int effectHandleMode=1;Unit*m_caster;SpellInfo*m_spellInfo;int*destTarget;void EffectAddFarsight(SpellEffIndex);};
@EFFECT@
int main(){Unit u;SpellInfo i;int dest=42;Spell s{1,&u,&i,&dest};s.EffectAddFarsight(0);assert(u.removed==1&&DynamicObject::created==1&&DynamicObject::duration==60000&&DynamicObject::views==1&&!DynamicObject::update);u.old=true;s.EffectAddFarsight(0);assert(DynamicObject::update);DynamicObject::success=false;s.EffectAddFarsight(0);assert(DynamicObject::destroyed==3&&DynamicObject::views==2);u.world=false;s.EffectAddFarsight(0);u.world=true;u.player=false;s.EffectAddFarsight(0);u.player=true;s.effectHandleMode=0;s.EffectAddFarsight(0);assert(DynamicObject::created==3);}
