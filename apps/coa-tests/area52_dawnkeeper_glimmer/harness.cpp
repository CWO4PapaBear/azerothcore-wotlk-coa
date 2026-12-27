#include <algorithm>
#include <cassert>
#include <cstdint>
#include <list>
#include <map>
#include <memory>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using AuraEffectHandleModes=int;
constexpr unsigned EFFECT_0=0,PROC_FLAG_DONE_PERIODIC=1;
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
struct Unit;struct Aura;using Player=Unit;
enum SpellSpecificType{SPELL_SPECIFIC_NORMAL,SPELL_SPECIFIC_JUDGEMENT,SPELL_SPECIFIC_MAGE_POLYMORPH};constexpr unsigned SPELL_AURA_CONTROL_VEHICLE=236;struct SpellInfo{unsigned Id=635;bool IsRankOf(SpellInfo const*other)const{return Id==other->Id;}SpellSpecificType GetSpellSpecific()const{return SPELL_SPECIFIC_NORMAL;}struct Effect{int CalcValue(Unit*)const{return 15;}};Effect Effects[3]{};unsigned GetSchoolMask()const{return 2;}};
struct HealInfo{unsigned heal=1000;Unit*target=nullptr;HealInfo()=default;HealInfo(Unit*,Unit*t,unsigned n,SpellInfo const*,unsigned):heal(n),target(t){}unsigned GetHeal()const{return heal;}};
struct AuraEffect{};
struct Threat{float total=0;void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*){total+=n;}};
struct Unit{unsigned guid=7;bool realm=true,alive=true,friendly=true,sameMap=true;std::set<std::pair<unsigned,unsigned>>auras;std::list<Aura*>single;std::vector<std::unique_ptr<Aura>>owned;std::vector<std::pair<Unit*,unsigned>>heals;Threat threat;Unit*ToUnit(){return this;}Player*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}bool HasAura(unsigned id,unsigned owner=0)const{for(auto const&a:auras)if(a.first==id&&(!owner||a.second==owner))return true;return false;}auto&GetSingleCastAuras(){return single;}bool IsAlive()const{return alive;}bool IsValidAssistTarget(Unit*u)const{return u->friendly;}bool IsInMap(Unit*u)const{return u->sameMap;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}void CastSpell(Unit*,unsigned,bool,void*,AuraEffect const*);int HealBySpell(HealInfo&h){heals.push_back({h.target,h.heal});return h.heal/2;}Threat&GetThreatMgr(){return threat;}};
struct Aura{unsigned id=979201,caster=7;Unit*owner=nullptr,*source=nullptr;bool removed=false;unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return caster;}Unit*GetOwner()const{return owner;}Unit*GetCaster()const{return source;}SpellInfo const*GetSpellInfo()const{static SpellInfo mark{979201};return &mark;}bool HasEffectType(unsigned)const{return false;}bool IsSingleTargetWith(Aura const*)const;void Remove(){removed=true;if(source)source->single.remove(this);if(owner)owner->auras.erase({id,caster});}};
void Unit::CastSpell(Unit*target,unsigned id,bool,void*,AuraEffect const*){assert(id==979201);if(target->HasAura(id,guid))return;auto a=std::make_unique<Aura>();a->owner=target;a->source=this;a->caster=guid;Aura*incoming=a.get();single.push_back(incoming);for(auto it=single.begin();it!=single.end();){if(*it!=incoming&&(*it)->IsSingleTargetWith(incoming)){(*it)->Remove();it=single.begin();}else ++it;}owned.push_back(std::move(a));target->auras.insert({id,guid});}
struct Manager{SpellInfo heal{979200},rate{979203};SpellInfo const*GetSpellInfo(unsigned id){return id==979200?&heal:id==979203?&rate:nullptr;}unsigned GetSpellTwinSource(unsigned id){return id;}unsigned GetFirstSpellInChain(unsigned id){return id;}}manager,*sSpellMgr=&manager;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->realm;}}
struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;SpellInfo*info=nullptr;HealInfo*heal=nullptr;unsigned type=0;Unit*GetActor()const{return actor;}Unit*GetActionTarget()const{return target;}HealInfo const*GetHealInfo()const{return heal;}SpellInfo const*GetSpellInfo()const{return info;}unsigned GetTypeMask()const{return type;}};
struct AuraScript{Unit*owner;Unit*GetTarget()const{return owner;}void PreventDefaultAction(){}};
@EXCLUSIVITY@
struct Glimmer:AuraScript{@METHODS@};
int main(){Unit owner,a,b,c,d,foreign;foreign.guid=99;SpellInfo source{25914};HealInfo heal;ProcEventInfo event{&owner,&a,&source,&heal};Glimmer script{{&owner}};AuraEffect effect;owner.auras.insert({979202,7});
assert(script.CheckProc(event));script.HandleProc(&effect,event);assert(a.HasAura(979201,7)&&owner.heals.size()==1&&owner.heals[0].second==150);
for(Unit*t:{&b,&c,&d}){event.target=t;script.HandleProc(&effect,event);}assert(owner.single.size()==3&&!a.HasAura(979201,7)&&b.HasAura(979201,7)&&c.HasAura(979201,7)&&d.HasAura(979201,7));
source.Id=19750;owner.heals.clear();script.HandleProc(&effect,event);assert(owner.heals.size()==3);for(auto const&h:owner.heals)assert(h.second==300);
c.auras.insert({53563,7});source.Id=635;script.HandleProc(&effect,event);assert(!c.HasAura(979201,7)&&owner.single.size()==2);
source.Id=25914;event.target=&a;a.auras.insert({53563,7});script.HandleProc(&effect,event);assert(!a.HasAura(979201,7));a.auras.erase({53563,7});a.auras.insert({53563,99});script.HandleProc(&effect,event);assert(a.HasAura(979201,7));
b.alive=false;d.friendly=false;a.sameMap=false;owner.heals.clear();source.Id=635;script.HandleProc(&effect,event);assert(owner.heals.empty());b.alive=true;d.friendly=true;a.sameMap=true;
for(unsigned fail=0;fail<6;++fail){auto bad=event;SpellInfo info=source;HealInfo h=heal;bad.info=&info;bad.heal=&h;owner.realm=true;if(fail==0)bad.actor=&foreign;if(fail==1)bad.type=1;if(fail==2)h.heal=0;if(fail==3)info.Id=979200;if(fail==4)owner.realm=false;if(fail==5)bad.target=nullptr;assert(!script.CheckProc(bad));}owner.realm=true;
a.auras.insert({979201,99});script.HandleRemove(&effect,0);assert(owner.single.empty()&&!a.HasAura(979201,7)&&a.HasAura(979201,99));
Unit legacy,x,y;legacy.realm=false;legacy.auras.insert({979202,7});legacy.CastSpell(&x,979201,true,nullptr,&effect);legacy.CastSpell(&y,979201,true,nullptr,&effect);assert(legacy.single.size()==1&&!x.HasAura(979201,7)&&y.HasAura(979201,7));
Unit absent,u,v;absent.CastSpell(&u,979201,true,nullptr,&effect);absent.CastSpell(&v,979201,true,nullptr,&effect);assert(absent.single.size()==1&&!u.HasAura(979201,7)&&v.HasAura(979201,7));

}
