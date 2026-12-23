#include "AscensionSummonedEffects.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using namespace AscensionSummonedEffects;using namespace std::chrono_literals;
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using ObjectGuid=uint32;using Milliseconds=std::chrono::milliseconds;using EvadeReason=int;using SpellEffIndex=unsigned;
constexpr unsigned UNIT_CREATED_BY_SPELL=1,UNIT_FLAG_PLAYER_CONTROLLED=1,UNIT_FLAG_NON_ATTACKABLE=2,UNIT_FLAG_NOT_SELECTABLE=4,REACT_PASSIVE=0,REACT_DEFENSIVE=1,EVENT_ACT=1,EVENT_OWNER_CHECK=2,EVENT_PLACE=3,EVENT_RETURN=4,EFFECT_0=0,MINE_POLL_MS=250,TRIGGERED_FULL_MASK=1,SPELLMOD_DURATION=1;
#define ASSERT(x) assert(x)
#define LOG_ERROR(...) ((void)0)
struct Unit;using Player=Unit;struct Creature;struct Map;
struct WorldObject {virtual Unit* ToUnit(){return nullptr;}};struct WorldLocation {float x=10,y=20,z=30;};
struct MotionController {unsigned clears=0,idles=0;void Clear(bool){++clears;}void MoveIdle(){++idles;}};
struct AuraEffect {void SetPeriodic(bool){}};struct Aura {AuraEffect* GetEffect(unsigned){return nullptr;}};
struct SpellCastTargets {void SetUnitTarget(Unit*){}void SetDst(Creature const&){} };
struct Effect {int MiscValue=80624,MiscValueB=61;float CalcRadius(Unit*)const{return 0;}};
using SpellEffectInfo=Effect;
struct SpellInfo {unsigned Id=92560;int duration=@DURATION@;std::array<Effect,3> Effects{};int GetDuration()const{return duration;}};
struct Manager {std::map<unsigned,SpellInfo> spells;SpellInfo const* GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}}manager;auto* sSpellMgr=&manager;
struct Props {unsigned Id=61;};struct PropStore {Props value;Props const* LookupEntry(unsigned id){assert(id==61);return &value;}}sSummonPropertiesStore;
struct Unit:WorldObject {unsigned guid=7,faction=35,level=50,entry=0,created=0,flags=UNIT_FLAG_PLAYER_CONTROLLED;bool world=true,player=true;Map* map=nullptr;int durationMod=0;Unit* ToUnit()override{return this;}Unit* ToPlayer(){return player?this:nullptr;}ObjectGuid GetGUID()const{return guid;}unsigned GetUInt32Value(unsigned field)const{assert(field==1);return created;}unsigned GetEntry()const{return entry;}bool HasUnitFlag(unsigned f){return flags&f;}unsigned GetFaction(){return faction;}unsigned GetLevel(){return level;}bool IsPlayer(){return player;}bool IsInWorld(){return world;}Map* GetMap(){return map;}Unit* GetSpellModOwner(){return this;}void ApplySpellMod(unsigned id,unsigned op,int& duration){assert(id==92560&&op==1);duration+=durationMod;}Unit* GetVictim(){return nullptr;}bool IsInCombatWith(Unit*){return false;}Unit* GetSelectedUnit(){return nullptr;}bool IsAlive(){return true;}};
struct Creature:Unit {ObjectGuid owner=0;unsigned reaction=99,casts=0;bool despawn=false,stopped=false;MotionController motion;Creature(){player=false;entry=80624;created=92560;flags=0;}void Update(unsigned){}ObjectGuid GetOwnerGUID(){return owner;}void SetOwnerGUID(ObjectGuid v){owner=v;}void SetUnitFlag(unsigned f){flags|=f;}void RemoveUnitFlag(unsigned f){flags&=~f;}void SetFaction(unsigned v){faction=v;}void SetLevel(unsigned v){level=v;}void SetReactState(unsigned v){reaction=v;}bool IsTotem(){return false;}void SetNativeDisplayId(unsigned){}void SetDisplayId(unsigned){}void DespawnOrUnsummon(){despawn=true;}Aura* AddAura(unsigned,Creature*){return nullptr;}template<class... T>void CastSpell(T...){++casts;}MotionController* GetMotionMaster(){return &motion;}void StopMoving(){stopped=true;}void SetMaxHealth(unsigned){}void SetHealth(unsigned){} };
struct Map {Creature output;unsigned entry=0,duration=0,spell=0;Unit* owner=nullptr;WorldLocation destination;Creature* SummonCreature(unsigned e,WorldLocation const& pos,Props const* p,unsigned d,Unit* o,unsigned s){assert(p&&p->Id==61);entry=e;duration=d;owner=o;spell=s;destination=pos;output.created=s;output.entry=e;output.map=this;return &output;}};
namespace AscensionFreePick {bool Applies(Unit const* p){return p&&p->player;}}
namespace Area52MysticRealm {bool UsesFreePickEngine(){return true;}}
std::map<ObjectGuid,Unit*> actors;namespace ObjectAccessor {Unit* GetUnit(Creature const&,ObjectGuid id){auto i=actors.find(id);return i==actors.end()?nullptr:i->second;}}
@ROW@
struct EventMap {uint32 now=0;std::multimap<uint32,uint32> pending;template<class D>void ScheduleEvent(unsigned id,D delay){pending.emplace(now+std::chrono::duration_cast<Milliseconds>(delay).count(),id);}void Update(unsigned n){now+=n;}unsigned ExecuteEvent(){if(pending.empty()||pending.begin()->first>now)return 0;auto i=pending.begin();unsigned id=i->second;pending.erase(i);return id;}};
struct ScriptedAI {Creature* me;unsigned attacks=0,evades=0;explicit ScriptedAI(Creature* p):me(p){}void AttackStart(Unit*){++attacks;}void EnterEvadeMode(int){++evades;}bool UpdateVictim(){return true;}void DoMeleeAttackIfReady(){++attacks;}};
namespace Acore {struct AnyPlayerInObjectRangeCheck {AnyPlayerInObjectRangeCheck(Creature*,float){}};template<class T>struct PlayerListSearcher {PlayerListSearcher(Creature*,std::list<Player*>&,T&){} };}
namespace Cell {template<class T>void VisitObjects(Creature*,T&,float){}}
void Outlive(Creature*,unsigned){}
struct AI:ScriptedAI {using ScriptedAI::ScriptedAI;EventMap events;Summon const* row=nullptr;ObjectGuid ownerGuid=0,targetGuid=0;unsigned charges=0,places=0,actions=0;bool featherConsumed=false;void Launch(Unit*){assert(false);}void Return(Unit*){assert(false);}void Act(Unit*){++actions;}void MoveInLineOfSight(Unit*){assert(false);}@AI@};
namespace Area52ArcaneBlast {void CaptureSummon(void*,Creature*,unsigned){}}
struct SummonScript {Unit* caster=nullptr;WorldLocation const* dest=nullptr;SpellInfo info;unsigned prevented=0;SpellInfo const* GetSpellInfo(){return &info;}Unit* GetCaster(){return caster;}WorldLocation const* GetHitDest(){return dest;}void PreventHitDefaultEffect(unsigned){++prevented;}void* GetSpell(){return nullptr;}int GetEffectValue(){return 0;}@SUMMON@};
@TEMP_ENUM@
enum class DeathState {Alive,Corpse,Dead};
struct TempSummon:Creature {Unit* summoner=nullptr;uint32 m_timer=0,m_lifetime=0;TempSummonType m_type=TEMPSUMMON_MANUAL_DESPAWN;DeathState m_deathState=DeathState::Alive;std::array<unsigned,1> m_spells{};bool m_ControlledByPlayer=false,m_CreatedByPlayer=false;Unit* GetSummonerUnit(){return summoner;}bool IsPet(){return false;}bool IsTrigger(){return false;}bool IsInCombat(){return false;}void UnSummon(){despawn=true;}void InitStats(unsigned);void Update(unsigned);};
struct Hooks {void OnPlayerBeforeTempSummonInitStats(Unit*,TempSummon*,uint32&){} }hooks;auto* sScriptMgr=&hooks;
@TEMPINIT@
@TEMPUPDATE@
int main()
{
 auto* row=Find(92560,80624,false);assert(row&&row->Kind==Behaviour::Anchor&&!row->Helper&&!row->Payload&&!row->Extra&&row->Path==Motion::Stay);
 Map map;Unit owner;owner.map=&map;actors[7]=&owner;WorldLocation dest;SummonScript script;script.caster=&owner;script.dest=&dest;script.Summon(0);assert(script.prevented==1&&map.entry==80624&&map.owner==&owner&&map.spell==92560&&map.duration==@DURATION@&&map.destination.x==10);
 owner.durationMod=1000;script.Summon(0);assert(map.duration==@DURATION@+1000);owner.durationMod=0;script.dest=nullptr;script.Summon(0);assert(script.prevented==2);script.dest=&dest;script.caster=nullptr;script.Summon(0);assert(script.prevented==2);script.caster=&owner;script.info.Id=0;script.Summon(0);assert(script.prevented==2);
 Creature creature;creature.map=&map;AI ai(&creature);ai.IsSummonedBy(&owner);assert(ai.row==row&&creature.owner==7&&creature.faction==35&&creature.level==50&&creature.reaction==REACT_PASSIVE&&(creature.flags&UNIT_FLAG_PLAYER_CONTROLLED));assert(creature.flags&UNIT_FLAG_NON_ATTACKABLE);ai.UpdateAI(0);assert(creature.motion.idles==1&&creature.stopped&&!creature.casts);ai.AttackStart(&owner);ai.EnterEvadeMode(0);ai.UpdateAI(1000);assert(!ai.attacks&&!ai.evades&&!ai.actions&&!creature.despawn);owner.world=false;ai.UpdateAI(1000);assert(creature.despawn);owner.world=true;
 Creature orphan;orphan.map=&map;AI orphanAI(&orphan);orphanAI.IsSummonedBy(nullptr);assert(orphan.despawn);Creature wrong;wrong.created=123;AI wrongAI(&wrong);wrongAI.IsSummonedBy(&owner);assert(wrong.despawn);Creature cross;cross.map=&map;AI crossAI(&cross);crossAI.IsSummonedBy(&owner);Map elsewhere;owner.map=&elsewhere;crossAI.UpdateAI(0);assert(cross.despawn);owner.map=&map;
 TempSummon lifetime;lifetime.summoner=&owner;lifetime.InitStats(@DURATION@);assert(lifetime.m_type==TEMPSUMMON_TIMED_DESPAWN&&lifetime.m_CreatedByPlayer);lifetime.Update(@DURATION@-1);assert(!lifetime.despawn&&lifetime.m_timer==1);lifetime.Update(1);assert(lifetime.despawn);TempSummon dead;dead.InitStats(@DURATION@);dead.m_deathState=DeathState::Dead;dead.Update(0);assert(dead.despawn);
}
