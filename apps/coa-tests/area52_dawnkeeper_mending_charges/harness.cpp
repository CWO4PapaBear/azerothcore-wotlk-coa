#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using ObjectGuid=unsigned;using TimePoint=unsigned;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,SPELLFAMILY_PRIEST=6,MAX_SPELL_EFFECTS=3,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1,PROC_ATTR_USE_STACKS_FOR_CHARGES=1;
#define LOG_DEBUG(...) ((void)0)
#define ASSERT(x) assert(x)
template<class T,class U>void AddPct(T&n,U p){n+=n*p/100;}
bool roll_chance_i(int n){assert(n==100);return true;}
struct Unit;using Player=Unit;struct AuraEffect;struct AuraApplication;struct ProcEventInfo;
struct Group{std::set<unsigned>members;bool IsMember(unsigned id)const{return members.contains(id);}};
struct SpellInfo{unsigned Id=41635,SpellFamilyName=6;std::array<unsigned,3>SpellFamilyFlags{0,32,0};struct Effect{float CalcRadius(Unit*)const{return 20;}};Effect Effects[3];bool HasAttribute(unsigned)const{return false;}};
struct SpellProcEntry{unsigned AttributesMask=0;};
struct Aura{unsigned id=41635,caster=7;bool usingCharges=true,removed=false;Unit*original=nullptr;AuraEffect*effect=nullptr;int GetCharges()const{return m_procCharges;}void SetCharges(int n){m_procCharges=n;}void SetUsingCharges(bool b){usingCharges=b;}bool IsUsingCharges()const{return usingCharges;}unsigned GetId()const{return id;}Unit*GetCaster()const{return original;}unsigned m_procCharges=5;bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return true;}void SetNeedClientUpdateForTargets(){}void AddProcCooldown(SpellProcEntry const*,TimePoint){}bool CallScriptProcHandlers(AuraApplication*,ProcEventInfo&){return false;}void CallScriptAfterProcHandlers(AuraApplication*,ProcEventInfo&){}AuraEffect*GetEffect(unsigned){return effect;}void ModStackAmount(int){assert(false);}void Remove(){removed=true;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void TriggerProcOnEvent(uint8,AuraApplication*,ProcEventInfo&);void ConsumeProcCharges(SpellProcEntry const*);};
struct Unit{unsigned guid=8,hp=900,maxhp=1000;float pos=0;bool player=true,pet=false,alive=true,hostile=false;Unit*owner=nullptr;Group*group=nullptr;std::map<std::pair<unsigned,unsigned>,Aura>auras;std::vector<std::array<int,3>>casts;int preservation=0,last=0;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool IsPet()const{return pet;}Unit*GetOwner()const{return owner;}unsigned GetOwnerGUID()const{return owner?owner->guid:0;}unsigned GetGUID()const{return guid;}Group*GetGroup()const{return group;}bool IsAlive()const{return alive;}bool IsHostileTo(Unit*u)const{return u->hostile;}bool IsWithinDistInMap(Unit*u,float radius)const{return std::abs(pos-u->pos)<=radius;}unsigned GetMaxHealth()const{return maxhp;}unsigned GetHealth()const{return hp;}AuraEffect const*GetAuraEffect(unsigned,unsigned)const;void CastSpell(Unit*target,unsigned id,bool){assert(id==41637);casts.push_back({int(id),int(target->guid),0});}void CastCustomSpell(Unit*target,unsigned id,int*value,void*,void*,bool,void*,AuraEffect const*,unsigned caster){casts.push_back({int(id),int(target->guid),*value});if(id!=33110){auto&a=target->auras[{id,caster}];a.id=id;a.caster=caster;a.m_procCharges=5;}}Aura*GetAura(unsigned id,unsigned caster){auto it=auras.find({id,caster});return it==auras.end()?nullptr:&it->second;}};
namespace AscensionFreePick{bool Enabled(){return true;}}
struct Manager{SpellProcEntry proc;SpellProcEntry const*GetSpellProcEntryForActor(unsigned,Player*)const{return &proc;}}manager,*sSpellMgr=&manager;
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}bool HasEffect(unsigned i)const{return i==0;}};
struct ProcEventInfo{SpellInfo const*GetSpellInfo()const{return nullptr;}};
struct AuraEffect{Aura*base=nullptr;Unit*caster=nullptr;SpellInfo info;int amount=500;int GetAmount()const{return amount;}Aura*GetBase()const{return base;}unsigned GetId()const{return info.Id;}SpellInfo const*GetSpellInfo()const{return &info;}Unit*GetCaster()const{return caster;}unsigned GetCasterGUID()const{return base->caster;}unsigned GetEffIndex()const{return 0;}void HandleRaidProcFromChargeWithValueAuraProc(AuraApplication*,ProcEventInfo&);void HandleProc(AuraApplication*a,ProcEventInfo&e){HandleRaidProcFromChargeWithValueAuraProc(a,e);}};
AuraEffect const*Unit::GetAuraEffect(unsigned id,unsigned slot)const{static AuraEffect effect;if(id!=278530)return nullptr;int n=slot?last:preservation;if(!n)return nullptr;effect.amount=n;return &effect;}
namespace Acore{@SELECT@
template<class Check>struct UnitLastSearcher{Unit*&found;Check&check;UnitLastSearcher(Unit*,Unit*&target,Check&c):found(target),check(c){}void visit(Unit*u){if(check(u))found=u;}};
}
std::vector<Unit*>world;
namespace Cell{template<class Searcher>void VisitObjects(Unit*,Searcher&s,float){for(auto*u:world)s.visit(u);}}
@PROC@
@AURA@
void Check(unsigned id){Unit owner,current,next,outside,dead,far,hostile,creature;owner.guid=7;next.guid=9;outside.guid=10;dead.guid=11;far.guid=12;hostile.guid=13;creature.guid=14;Group group{{7,8,9,11,12,13,14}},other{{10}};for(Unit*u:{&owner,&current,&next,&dead,&far,&hostile,&creature})u->group=&group;outside.group=&other;next.hp=100;outside.hp=0;dead.hp=0;dead.alive=false;far.hp=0;far.pos=21;hostile.hp=0;hostile.hostile=true;creature.hp=0;creature.player=false;world={&current,&outside,&dead,&far,&hostile,&creature,&next};
for(unsigned charges=1;charges<=5;++charges){Aura aura;aura.id=id;aura.original=&owner;aura.m_procCharges=charges;AuraEffect effect;effect.base=&aura;effect.caster=&owner;effect.info.Id=id;aura.effect=&effect;AuraApplication app{&current};ProcEventInfo event;current.casts.clear();next.auras.clear();aura.PrepareProcToTrigger(&app,event,0);aura.TriggerProcOnEvent(1,&app,event);assert(aura.removed);assert(current.casts.back()==(std::array<int,3>{33110,8,500}));if(charges>1){assert(current.casts.size()==3);assert(current.casts[1]==(std::array<int,3>{int(id),9,500}));assert(next.GetAura(id,7)&&next.GetAura(id,7)->m_procCharges==charges-1&&!next.GetAura(id,99));}else assert(current.casts.size()==1);}
Aura aura;aura.id=id;aura.original=&owner;aura.m_procCharges=2;aura.m_procCharges=2;AuraEffect effect;effect.base=&aura;effect.caster=&owner;effect.info.Id=id;aura.effect=&effect;AuraApplication app{&current};ProcEventInfo event;owner.preservation=100;next.auras.clear();aura.PrepareProcToTrigger(&app,event,0);aura.TriggerProcOnEvent(1,&app,event);assert(next.GetAura(id,7)->m_procCharges==2);owner.preservation=0;owner.last=50;aura.removed=false;aura.m_procCharges=1;aura.m_procCharges=1;current.casts.clear();aura.PrepareProcToTrigger(&app,event,0);aura.TriggerProcOnEvent(1,&app,event);assert(current.casts.back()[2]==750);owner.last=0;
world.clear();aura.removed=false;aura.m_procCharges=5;current.casts.clear();aura.PrepareProcToTrigger(&app,event,0);aura.TriggerProcOnEvent(1,&app,event);assert(current.casts.size()==1&&aura.removed);
effect.caster=nullptr;aura.original=nullptr;aura.removed=false;aura.m_procCharges=5;current.casts.clear();aura.PrepareProcToTrigger(&app,event,0);aura.TriggerProcOnEvent(1,&app,event);assert(current.casts.size()==1&&aura.removed);
}
int main(){@CASES@}
