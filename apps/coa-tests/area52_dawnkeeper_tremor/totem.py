from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];here=Path(__file__).parent
s=(root/'src/server/game/Entities/Totem/Totem.cpp').read_text()
def method(sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native='\n'.join(method(sig) for sig in ['void Totem::Update(','void Totem::InitSummon(','void Totem::UnSummon('])
import os,struct
scope=Path(os.environ['DAWNKEEPER_SCOPE']);records=json.loads((scope/'dependency-records.json').read_text());template=json.loads((scope/'tremor-creature.json').read_text());assert template['spells']==[[5913,0,8145]]
r=records['8143']['fields'];assert r[71]==28 and r[110]==5913 and r[113]==81 and r[40]==9
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);dur={x[0]:x[1] for x in struct.iter_unpack('<4i',raw[20:20+n*z])};assert dur[9]==30000
cases=['Check(8143,5913,8145);']
code=r'''
#include <cassert>
#include <cstdint>
#include <chrono>
#include <vector>
#include <utility>
using uint32=std::uint32_t;using uint8=std::uint8_t;using Milliseconds=std::chrono::milliseconds;using namespace std::chrono_literals;
constexpr int TOTEM_PASSIVE=0,SUMMON_TYPE_LIGHTWELL=1,SUMMON_SLOT_TOTEM_FIRE=1,MAX_TOTEM_SLOT=5,UNIT_CREATED_BY_SPELL=1,SENTRY_TOTEM_ENTRY=3968,REACT_AGGRESSIVE=2;
enum class TotemSpellIds{FireTotemSpell=3599,SentryTotemSpell=6495};enum class VisibilityDistanceType{Infinite};
struct Guid{int value=0;bool operator==(Guid o)const{return value==o.value;}void Clear(){value=0;}};
struct Unit;struct GroupReference{Unit*source;GroupReference*following=nullptr;GroupReference*next(){return following;}Unit*GetSource(){return source;}};
struct Group{GroupReference*first=nullptr;GroupReference*GetFirstMember(){return first;}bool SameSubGroup(Unit*,Unit*);};
struct Events{int delayed=0;template<class T,class D>void AddEventAtOffset(T,D){++delayed;}};
struct Motion{int falls=0;void MoveFall(){++falls;}};
struct Unit{bool alive=true,player=true,inmap=true,water=true;int subgroup=1,casts=0,lastCast=0,removed=0,combat=0;Guid guid{42};Guid m_SummonSlot[5];Group*group=nullptr;Events m_Events;Motion motion;std::vector<std::pair<int,int>>auraRemovals;
 bool IsAlive(){return alive;}Unit*ToPlayer(){return player?this:nullptr;}bool IsInMap(Unit*u){return inmap&&u->inmap;}Guid GetGUID(){return guid;}Group*GetGroup(){return group;}void CastSpell(Unit*,int spell,bool){++casts;lastCast=spell;}void RemoveAurasDueToSpell(int spell,Guid caster={}){auraRemovals.push_back({spell,caster.value});}void SendAutoRepeatCancel(Unit*){}void SendCooldownEvent(void const*,int,void*,bool){}void CombatStop(){++combat;}void AddObjectToRemoveList(){++removed;}void SetReactState(int){}void setActive(bool){}void SetVisibilityDistanceOverride(VisibilityDistanceType){}bool IsInWater(){return water;}Motion*GetMotionMaster(){return &motion;}};using Player=Unit;
bool Group::SameSubGroup(Unit*a,Unit*b){return a->subgroup==b->subgroup;}
struct Creature:Unit{int updates=0;void Update(uint32){++updates;}};struct Minion:Creature{int initializations=0;void InitSummon(){++initializations;}};
struct SpellInfo{};struct Manager{SpellInfo info;SpellInfo const*GetSpellInfo(int){return &info;}}manager;auto*sSpellMgr=&manager;
struct Properties{int Type=0;};struct Totem:Minion{Unit*owner=nullptr;uint32 m_duration=30000;int m_type=0,parent=0,entry=0,spell=0;Properties props;Properties*m_Properties=&props;Unit*GetOwner(){return owner;}int GetSpell(int slot=0){return slot?0:spell;}int GetEntry(){return entry;}int GetUInt32Value(int){return parent;}void Update(uint32);void InitSummon();void UnSummon(Milliseconds=0ms);};
struct ForcedUnsummonDelayEvent{ForcedUnsummonDelayEvent(Totem&) {}};
@NATIVE@
void Check(int parent,int entry,int spell){Unit owner,member,other;other.subgroup=2;GroupReference tail{&other},head{&member,&tail};Group group{&head};owner.group=&group;Totem t;t.owner=&owner;t.parent=parent;t.entry=entry;t.spell=spell;owner.m_SummonSlot[3]=t.GetGUID();t.InitSummon();assert(t.initializations==1&&t.casts==1&&t.lastCast==spell);t.Update(29999);assert(t.m_duration==1&&t.removed==0&&t.updates==1);t.Update(1);assert(t.removed==1&&owner.m_SummonSlot[3].value==0&&t.auraRemovals.back()==std::make_pair(spell,42)&&owner.auraRemovals.back()==std::make_pair(spell,42)&&member.auraRemovals.size()==1&&other.auraRemovals.empty());
 Totem dead;dead.owner=&owner;dead.spell=spell;dead.alive=false;dead.Update(1);assert(dead.removed==1);Totem orphan;orphan.spell=spell;orphan.Update(1);assert(orphan.removed==1);Totem ownerdead;ownerdead.owner=&owner;ownerdead.spell=spell;owner.alive=false;ownerdead.Update(1);assert(ownerdead.removed==1);owner.alive=true;Totem delayed;delayed.owner=&owner;delayed.UnSummon(10ms);assert(delayed.m_Events.delayed==1&&delayed.removed==0);
}
int main(){@CASES@}
'''.replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS TremorTotem30sec native Totem initialization/passive aura cast, exact lifetime expiry, dead owner/self/missing-owner despawn, delayed unsummon dispatch, slot clearing and caster-specific aura cleanup. Creature spell mapping from bounded DevDB readback; underlying aura removal propagation and spatial grouping have companion native fixtures.')
