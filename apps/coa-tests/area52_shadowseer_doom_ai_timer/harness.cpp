
#include <cassert>
#include <cstdint>
#include <deque>
#include <vector>
#include <initializer_list>
using uint32=unsigned;using int32=int;
@ENUMS@
constexpr unsigned SMARTCAST_INTERRUPT_PREVIOUS=1;
#define ASSERT assert
bool chooseMaximum=false;unsigned urand(unsigned min,unsigned max){return chooseMaximum?max:min;}
struct Unit{bool engaged=true,casting=false;bool IsEngaged(){return engaged;}bool IsActionPreventedByCasting(){return casting;}};
struct SmartScriptHolder
{
 static constexpr int DEFAULT_PRIORITY=0;int priority=0;unsigned timer=0,event_id=0,type=0,scriptType=0;bool active=false,enableTimed=false;
 struct Event{unsigned event_phase_mask=0;struct Range{unsigned min=0,max=0,repeatMin=0,repeatMax=0;}minMaxRepeat;struct Near{unsigned firstTimer=0;}nearPlayer;struct Distance{unsigned repeat=0;}distance;struct NearUnit{unsigned timer=0;}nearUnit;}event;
 struct Action{struct Cast{unsigned castFlags=0,spell=0;}cast;}action;
 unsigned GetEventType()const{return type;}unsigned GetActionType()const{return 11;}unsigned GetScriptType()const{return scriptType;}
};
struct SmartScriptFrame{SmartScriptHolder&holder;Unit*unit;unsigned var0,var1;bool bvar;void*spell;void*gob;};
using SmartAIEventList=std::vector<SmartScriptHolder>;
struct SmartScript
{
 explicit SmartScript(Unit*u):me(u){}Unit*me;int events=0,mCurrentPriority=1;bool phase=true,mEventSortingRequired=false;std::deque<SmartScriptFrame>executionStack;SmartAIEventList mTimedActionList;
 bool IsInPhase(unsigned){return phase;}void InitTimer(SmartScriptHolder&);void RecalcTimer(SmartScriptHolder&,unsigned,unsigned);void UpdateTimer(SmartScriptHolder&,unsigned);void RaisePriority(SmartScriptHolder&);
 void ProcessEvent(SmartScriptHolder&e,Unit*,unsigned,unsigned,bool,void*,void*){++events;RecalcTimer(e,e.event.minMaxRepeat.repeatMin,e.event.minMaxRepeat.repeatMax);}
};
@NATIVE@
void Run(unsigned type,unsigned min,unsigned max,unsigned repeatMin,unsigned repeatMax,unsigned spell)
{
 for (bool upper:{false,true})
 {
  chooseMaximum=upper;Unit unit;SmartScript engine{&unit};SmartScriptHolder e;e.type=type;e.action.cast.spell=spell;e.event.minMaxRepeat={min,max,repeatMin,repeatMax};engine.InitTimer(e);unsigned expected=upper?max:min;assert(e.timer==expected&&!e.active);
  engine.UpdateTimer(e,expected);assert(e.timer==0&&!engine.events);engine.UpdateTimer(e,1);assert(engine.events==1&&e.timer==(upper?repeatMax:repeatMin));
  e.timer=0;unit.casting=true;engine.UpdateTimer(e,1);assert(engine.events==1&&e.timer==1200&&e.priority!=0);unit.casting=false;engine.UpdateTimer(e,1201);assert(engine.events==2&&e.priority==0);
  e.timer=100;e.event.event_phase_mask=1;engine.phase=false;engine.UpdateTimer(e,1000);assert(e.timer==100&&engine.events==2);engine.phase=true;e.event.event_phase_mask=0;
  if (type==SMART_EVENT_UPDATE_IC){unit.engaged=false;engine.UpdateTimer(e,1000);assert(e.timer==100&&engine.events==2);}
 }
}
int main(){@CASES@}
