#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=unsigned;
constexpr unsigned PROC_FLAG_DONE_PERIODIC=1,PROC_HIT_CRITICAL=2,GROWING_LIGHT_BEACON_BONUS=977990;
constexpr std::array<unsigned,4> BEACON_OF_LIGHT={53563,1153563,1253563,1567798};
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
struct Unit;using Player=Unit;
struct SpellInfo{unsigned Id=635,MaxAffectedTargets=3,school=2;unsigned GetSchoolMask()const{return school;}};
struct HealInfo{Unit*healer=nullptr,*target=nullptr;unsigned heal=1000;SpellInfo const*info=nullptr;HealInfo()=default;HealInfo(Unit*a,Unit*b,unsigned n,SpellInfo const*s,unsigned):healer(a),target(b),heal(n),info(s){}unsigned GetHeal()const{return heal;}};
struct AuraEffect{int GetAmount()const{return 8;}};
struct Threat{float total=0;void ForwardThreatForAssistingMe(Unit*,float amount,SpellInfo const*){total+=amount;}};
struct Cast{Unit*target;unsigned spell;};
struct Unit{unsigned guid=7;bool realm=true,alive=true,totem=false,friendly=true,los=true;float pos=0,health=100;std::set<std::pair<unsigned,unsigned>>auras;std::vector<Cast>casts;std::vector<std::pair<Unit*,unsigned>>heals;Threat threat;Player*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}bool HasAura(unsigned id,unsigned owner=0)const{for(auto const&a:auras)if(a.first==id&&(!owner||a.second==owner))return true;return false;}bool MatchesSpellInteraction(unsigned,unsigned)const;void CastSpell(Unit*target,unsigned id,bool,void* =nullptr,AuraEffect const* =nullptr){casts.push_back({target,id});}bool IsAlive()const{return alive;}bool IsTotem()const{return totem;}bool IsValidAssistTarget(Unit*target)const{return target->friendly;}bool IsWithinLOSInMap(Unit*target)const{return target->los;}float GetHealthPct()const{return health;}int32 HealBySpell(HealInfo&info){heals.push_back({info.target,info.heal});return int32(info.heal/2);}Threat&GetThreatMgr(){return threat;}};
struct Manager{std::map<unsigned,unsigned>roots;SpellInfo radiance{270665};SpellInfo const*GetSpellInfo(unsigned id){return id==270665?&radiance:nullptr;}unsigned GetFirstSpellInChain(unsigned id){return roots.contains(id)?roots[id]:id;}unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
bool Unit::MatchesSpellInteraction(unsigned id,unsigned root)const{return manager.GetFirstSpellInChain(id)==root;}
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->realm;}}
std::vector<Unit*>world;
namespace Acore{struct AnyFriendlyUnitInObjectRangeCheck{Unit*center,*caster;float radius;AnyFriendlyUnitInObjectRangeCheck(Unit*a,Unit*b,float c):center(a),caster(b),radius(c){}};template<class T>struct UnitListSearcher{std::list<Unit*>&out;T&check;UnitListSearcher(Unit*,std::list<Unit*>&o,T&c):out(o),check(c){}};}
namespace Cell{template<class T>void VisitObjects(Unit*,T&search,float){for(auto*u:world)if(u->friendly&&std::abs(u->pos-search.check.center->pos)<=search.check.radius)search.out.push_back(u);}}
struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;SpellInfo*info=nullptr;HealInfo*heal=nullptr;unsigned type=0,hit=2;Unit*GetActor()const{return actor;}Unit*GetActionTarget()const{return target;}SpellInfo const*GetSpellInfo()const{return info;}HealInfo const*GetHealInfo()const{return heal;}unsigned GetTypeMask()const{return type;}unsigned GetHitMask()const{return hit;}};
struct AuraScript{Unit*owner;SpellInfo parent{81520};Unit*GetTarget()const{return owner;}SpellInfo const*GetSpellInfo()const{return &parent;}void PreventDefaultAction(){}};
struct Growing:AuraScript{@GROWING@};struct Dawning:AuraScript{@DAWNING@};
int main(){@ROOTS@ Unit owner,beacon,a,b,c,dead,blocked,hostile,far,totem;owner.guid=7;beacon.guid=8;beacon.auras.insert({53563,7});a.health=30;b.health=10;c.health=20;dead.alive=false;blocked.los=false;hostile.friendly=false;far.pos=8.01f;totem.totem=true;world={&a,&beacon,&dead,&blocked,&hostile,&far,&c,&b,&totem};SpellInfo source;HealInfo heal;ProcEventInfo event{&owner,&beacon,&source,&heal};Growing growing{{&owner}};AuraEffect effect;
for(auto [id,root]:manager.roots)if(root==635||root==19750){source.Id=id;owner.casts.clear();owner.heals.clear();a.threat.total=b.threat.total=c.threat.total=0;assert(growing.CheckProc(event));growing.HandleProc(&effect,event);assert(owner.casts.size()==2&&owner.casts[0].spell==977990&&owner.casts[1].spell==986035);assert(owner.heals.size()==3&&owner.heals[0].first==&b&&owner.heals[1].first==&c&&owner.heals[2].first==&a);for(auto const&h:owner.heals)assert(h.second==200);assert(a.threat.total==50&&b.threat.total==50&&c.threat.total==50);}
source.Id=635;
for(unsigned fail=0;fail<6;++fail){auto e=event;SpellInfo s=source;HealInfo h=heal;e.info=&s;e.heal=&h;Unit foreign;foreign.guid=99;if(fail==0)e.actor=&foreign;if(fail==1)e.type=1;if(fail==2)h.heal=0;if(fail==3)s.Id=20473;if(fail==4)e.target=nullptr;if(fail==5)e.heal=nullptr;assert(!growing.CheckProc(e));}
beacon.auras={{53563,99}};assert(!growing.CheckProc(event));beacon.auras={{53563,7}};
owner.realm=false;owner.heals.clear();growing.HandleProc(&effect,event);assert(owner.heals.empty());owner.realm=true;
Dawning dawn{{&owner}};owner.auras={{979164,7},{53576,7},{54149,7}};
for(auto [id,root]:manager.roots)if(root==25914||root==25912){source.Id=id;owner.casts.clear();dawn.HandleDawningLight(&effect,event);assert(owner.casts.size()==1&&owner.casts[0].spell==854149);}
source.Id=25914;
for(unsigned fail=0;fail<8;++fail){auto e=event;owner.auras={{979164,7},{53576,7},{54149,7}};owner.realm=true;source.Id=25914;if(fail==0)owner.auras.erase({979164,7});if(fail==1)owner.auras.erase({53576,7});if(fail==2)owner.auras.erase({54149,7});if(fail==3)owner.auras.insert({986033,7});if(fail==4)e.type=1;if(fail==5)e.hit=1;if(fail==6)owner.realm=false;if(fail==7)source.Id=635;owner.casts.clear();dawn.HandleDawningLight(&effect,e);assert(owner.casts.empty());}
}
