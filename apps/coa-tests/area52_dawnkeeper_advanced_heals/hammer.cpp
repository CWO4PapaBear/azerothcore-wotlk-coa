#include "AscensionSummonedEffects.h"
#include <cassert>
#include <chrono>
#include <cstdint>
#include <list>
#include <set>
#include <vector>
using namespace AscensionSummonedEffects;using namespace std::chrono_literals;using Milliseconds=std::chrono::milliseconds;using uint32=unsigned;using ObjectGuid=unsigned;using int32=int;
enum{UNIT_CREATED_BY_SPELL=0,UNIT_FLAG_PLAYER_CONTROLLED=1,UNIT_FLAG_NON_ATTACKABLE=2,UNIT_FLAG_NOT_SELECTABLE=4,REACT_PASSIVE=0,REACT_DEFENSIVE=1,EFFECT_0=0,TRIGGERED_FULL_MASK=1,EVENT_PLACE=1,EVENT_OWNER_CHECK=2,EVENT_ACT=3,MINE_POLL_MS=250};
struct Unit;struct Creature;struct TempSummon;struct AuraEffect{void SetPeriodic(bool){}};struct Aura{AuraEffect effect;AuraEffect*GetEffect(unsigned){return &effect;}};struct Position{};
struct SpellCastTargets{void SetUnitTarget(Unit*){}template<class T>void SetDst(T const&){}};
struct SpellInfo{struct Effect{float CalcRadius(Unit*)const{return 10;}}Effects[3];};
struct Manager{SpellInfo const*GetSpellInfo(unsigned){return nullptr;}}manager,*sSpellMgr=&manager;
struct Unit{unsigned guid=7,faction=35,level=40;bool realm=true;virtual~Unit()=default;virtual Creature*ToCreature(){return nullptr;}virtual TempSummon*ToTempSummon(){return nullptr;}Unit*ToUnit(){return this;}Unit*ToPlayer(){return this;}unsigned GetGUID(){return guid;}bool HasUnitFlag(unsigned){return true;}bool IsPlayer(){return true;}bool IsInCombatWith(Unit*){return false;}Unit*GetSelectedUnit(){return nullptr;}Unit*GetVictim(){return nullptr;}unsigned GetFaction(){return faction;}unsigned GetLevel(){return level;}virtual unsigned GetUInt32Value(unsigned)const{return 0;}virtual unsigned GetEntry()const{return 0;}virtual float GetPositionX(){return 1;}virtual float GetPositionY(){return 2;}virtual float GetPositionZ(){return 3;}std::vector<unsigned>calls;unsigned last=0,original=0;void CastSpell(Unit*,unsigned id,bool,void* = nullptr,void const* = nullptr,unsigned = 0){last=id;calls.push_back(id);}void CastSpell(float,float,float,unsigned id,bool,void*,AuraEffect const*,unsigned owner){last=id;calls.push_back(id);original=owner;}template<class...T>void CastSpell(SpellCastTargets const&,T...){}};using Player=Unit;using WorldObject=Unit;
struct TempSummon:Unit{Unit*summoner=nullptr;TempSummon*ToTempSummon()override{return this;}Unit*GetSummonerUnit(){return summoner;}};
struct Creature:TempSummon{unsigned entry=0,created=0,owner=0;bool removed=false;Creature*ToCreature()override{return this;}unsigned GetUInt32Value(unsigned)const override{return created;}unsigned GetEntry()const override{return entry;}unsigned GetOwnerGUID(){return owner;}void SetOwnerGUID(unsigned n){owner=n;}void SetUnitFlag(unsigned){}void RemoveUnitFlag(unsigned){}void SetFaction(unsigned n){faction=n;}void SetLevel(unsigned n){level=n;}void SetReactState(unsigned){}bool IsTotem(){return false;}void SetNativeDisplayId(unsigned){}void SetDisplayId(unsigned){}void DespawnOrUnsummon(){removed=true;}Aura*AddAura(unsigned,Creature*){return nullptr;}void*AI(){return nullptr;}};
namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
@METHODS@
void Outlive(Creature*,unsigned){}
struct Events{template<class T>void ScheduleEvent(unsigned,T){}};
struct AI{Creature*me=nullptr;Summon const*row=nullptr;ObjectGuid ownerGuid=0,targetGuid=0;unsigned charges=0;Events events;bool Fights(){return row&&row->Kind==Behaviour::Attack;}@INIT@};
struct npc_ascension_summoned_effect{void Slow(){}};
#define CAST_AI(type,value) static_cast<type*>(value)
void Freeze(Creature*,Summon const&,Unit*,AuraEffect const*){assert(false);}
std::list<Unit*>EnemiesNear(Creature*,Unit*,float){return {};}
struct Tick{Creature*target;unsigned id;Creature*GetTarget(){return target;}unsigned GetId(){return id;}void PreventDefaultAction(){}@TICK@};
int main(){Unit owner;AuraEffect effect;@CASES@ Creature missing;AI ai;ai.me=&missing;ai.IsSummonedBy(&owner);assert(missing.removed);}
