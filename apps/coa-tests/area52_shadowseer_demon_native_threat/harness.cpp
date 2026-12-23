#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint32=uint32_t;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_ATTR1_NO_THREAT=1,SPELL_ATTR3_SUPPRESS_TARGET_PROCS=2;
template<class A,class B>float CalculatePct(A a,B b){return a*b/100.f;}
struct Unit;struct ThreatReference;
struct SpellInfo{unsigned flags=0;bool HasAttribute(unsigned n)const{return flags&n;}};
struct CombatManager{bool admit=true;std::vector<Unit*>combat;bool SetInCombatWith(Unit*u){if(!admit)return false;combat.push_back(u);return true;}bool IsInCombatWith(unsigned){return false;}};
struct ThreatManager{Unit*_owner;bool list=true,_needClientUpdate=false;std::map<unsigned,ThreatReference*>_myThreatListEntries,byMe;std::vector<std::pair<unsigned,unsigned>>_redirectInfo;ThreatReference*_currentVictimRef=nullptr;unsigned ai=0;explicit ThreatManager(Unit*u):_owner(u){}bool CanHaveThreatList(){return list;}float CalculateModifiedThreat(float n,Unit*,SpellInfo const*,unsigned){return n*2;}void PutThreatListRef(unsigned id,ThreatReference*r){_myThreatListEntries[id]=r;}void PutThreatenedByMeRef(unsigned id,ThreatReference*r){byMe[id]=r;}void UpdateVictim(){++ai;_currentVictimRef=_myThreatListEntries.begin()->second;}void ProcessAIUpdates(){++ai;}void AddThreat(Unit*,float,SpellInfo const*,bool=false,bool=false,uint32=0);};
struct Unit{unsigned guid=1;bool alive=true,eligible=true,friendly=false,engaged=true;CombatManager combat;ThreatManager mgr;Unit(unsigned id=1):guid(id),mgr(this){}unsigned GetGUID(){return guid;}bool IsAlive(){return alive;}bool CanHaveThreatList(){return eligible;}bool IsFriendlyTo(Unit*){return friendly;}bool IsEngaged(){return engaged;}CombatManager&GetCombatManager(){return combat;}ThreatManager&GetThreatMgr(){return mgr;}};
struct ThreatReference{enum{ONLINE_STATE_ONLINE,ONLINE_STATE_SUPPRESSED,ONLINE_STATE_OFFLINE};ThreatManager&_mgr;Unit*_victim;float _baseAmount=0;int _online=ONLINE_STATE_ONLINE;bool suppressed=false;unsigned up=0,down=0;ThreatReference(ThreatManager*m,Unit*u):_mgr(*m),_victim(u){}int GetOnlineState(){return _online;}bool ShouldBeSuppressed(){return suppressed;}bool IsOnline(){return _online==ONLINE_STATE_ONLINE;}void HeapNotifyIncreased(){++up;}void HeapNotifyDecreased(){++down;}void UpdateOffline(){}void AddThreat(float);};using ThreatReferenceImpl=ThreatReference;
std::map<unsigned,Unit*>actors;namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned id){auto it=actors.find(id);return it==actors.end()?nullptr:it->second;}}
namespace LocalLevelScaling{float PoolThreatFor(Unit*,Unit*,float n){return n;}}
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;int damage=0;void EffectThreat(unsigned);};
@NATIVE@
void Run(unsigned id,int amount){(void)id;Unit pet(1),enemy(2),other(3);SpellInfo info;Spell s{1,&enemy,&pet,&info,amount};s.EffectThreat(0);assert(enemy.mgr._myThreatListEntries.size()==1&&pet.mgr.byMe.size()==1&&enemy.mgr.ai==1);auto*ref=enemy.mgr._myThreatListEntries.at(1);assert(ref->_baseAmount==std::max(amount,0));s.EffectThreat(0);assert(ref->_baseAmount==std::max(amount*2,0));ref->_baseAmount=10000;s.EffectThreat(0);assert(ref->_baseAmount==std::max(10000+amount,0));auto*unrelated=new ThreatReference(&enemy.mgr,&other);unrelated->_baseAmount=123;enemy.mgr._myThreatListEntries[3]=unrelated;s.EffectThreat(0);assert(unrelated->_baseAmount==123);ref->_baseAmount=1;ref->_online=ThreatReference::ONLINE_STATE_SUPPRESSED;ref->suppressed=true;s.EffectThreat(0);assert(ref->_baseAmount==1);ref->suppressed=false;s.EffectThreat(0);assert(ref->_online==ThreatReference::ONLINE_STATE_ONLINE&&ref->_baseAmount==std::max(1+amount,0));enemy.combat.admit=false;auto before=ref->_baseAmount;s.EffectThreat(0);assert(ref->_baseAmount==before);enemy.combat.admit=true;info.flags=SPELL_ATTR1_NO_THREAT;s.EffectThreat(0);assert(ref->_baseAmount==before);info.flags=SPELL_ATTR3_SUPPRESS_TARGET_PROCS;enemy.engaged=false;s.EffectThreat(0);assert(ref->_baseAmount==before);delete ref;delete unrelated;}
int main(){@CASES@
{Unit pet(1),enemy(2);enemy.mgr.list=false;SpellInfo info;Spell s{1,&enemy,&pet,&info,500};s.EffectThreat(0);assert(enemy.mgr._myThreatListEntries.empty()&&enemy.combat.combat.size()==1);}
{Unit pet(1),enemy(2),owner(3);actors[3]=&owner;pet.mgr._redirectInfo={{3,30}};SpellInfo info;Spell s{1,&enemy,&pet,&info,100};s.EffectThreat(0);assert(std::abs(enemy.mgr._myThreatListEntries.at(1)->_baseAmount-70)<.01f&&std::abs(enemy.mgr._myThreatListEntries.at(3)->_baseAmount-30)<.01f);for(auto const&[id,r]:enemy.mgr._myThreatListEntries){(void)id;delete r;}}
}
