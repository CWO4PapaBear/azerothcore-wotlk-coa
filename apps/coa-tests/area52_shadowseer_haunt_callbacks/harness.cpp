#include <algorithm>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using AuraEffectHandleModes=unsigned;
constexpr unsigned EFFECT_1=1,SPELL_AURA_DUMMY=4,AURA_EFFECT_HANDLE_REAL_OR_REAPPLY_MASK=5,SPELL_WARLOCK_HAUNT_HEAL=48210,SPELL_WARLOCK_HAUNT_HEAL_REBORN=1148210;
template<class A,class B>int CalculatePct(A base,B percent){return int(base*float(percent)/100);}
struct SpellInfo{unsigned Id=48210;};
struct AuraEffect{int amount=100;int GetAmount()const{return amount;}void SetAmount(int value){amount=value;}};
struct Aura{AuraEffect effect;AuraEffect*GetEffect(unsigned index){return index==1?&effect:nullptr;}};
struct Group;struct Unit;using Player=Unit;
struct GroupReference{Unit*source=nullptr;GroupReference*following=nullptr;Unit*GetSource(){return source;}GroupReference*next(){return following;}};
struct Group{GroupReference*first=nullptr;GroupReference*GetFirstMember(){return first;}};
struct Unit{bool player=true,alive=true,sameMap=true;float distance=0,health=100;unsigned calls=0;int last=0;std::set<unsigned>auras;Group*group=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool HasAura(unsigned id)const{return auras.contains(id);}Group*GetGroup(){return group;}bool IsAlive()const{return alive;}bool IsInMap(Unit*)const{return sameMap;}bool IsWithinDistInMap(Unit*,float range)const{return distance<=range;}float GetHealthPct()const{return health;}void CastCustomSpell(Unit*target,unsigned,int*amount,void*,void*,bool triggered){assert(triggered);++target->calls;target->last=*amount;}void CastCustomSpell(Unit*target,unsigned id,int*amount,void*a,void*b,bool triggered,void*,AuraEffect const*,unsigned guid){assert(guid==7);CastCustomSpell(target,id,amount,a,b,triggered);}};
struct HookRecord{unsigned effect,type,mode;};struct Hook{std::vector<HookRecord>records;void operator+=(HookRecord record){records.push_back(record);}};
#define PrepareSpellScript(...) public:
#define PrepareAuraScript(...) public:
#define SpellHitFn(...) HookRecord{0,0,1}
#define AuraEffectRemoveFn(method,effect,type,mode) HookRecord{effect,type,mode}
bool helperPresent=true;
struct SpellScript{virtual~SpellScript()=default;virtual void Register(){}Unit*original=nullptr,*caster=nullptr,*hit=nullptr;Aura*aura=nullptr;int damage=0,heal=0;SpellInfo info;Hook AfterHit;Unit*GetOriginalCaster(){return original;}Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return hit;}Aura*GetHitAura(){return aura;}int GetHitDamage(){return damage;}int GetHitHeal(){return heal;}SpellInfo const*GetSpellInfo(){return &info;}};
struct AuraScript{virtual~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*caster=nullptr,*target=nullptr;unsigned id=48181;Hook OnEffectRemove;bool ValidateSpellInfo(std::initializer_list<unsigned>ids){return ids.size()==1&&*ids.begin()==48210&&helperPresent;}Unit*GetCaster(){return caster;}Unit*GetTarget(){return target;}unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return 7;}};
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
@CONSTANTS@
@CLASSES@
int main(){spell_warl_haunt hit;hit.Register();assert(hit.AfterHit.records.size()==1);Aura aura;hit.aura=&aura;hit.damage=1234;hit.HandleAfterHit();assert(aura.effect.amount==1234);spell_warl_haunt_aura removed;assert(removed.Validate(nullptr));helperPresent=false;assert(!removed.Validate(nullptr));helperPresent=true;removed.Register();assert(removed.OnEffectRemove.records.size()==1);auto hook=removed.OnEffectRemove.records[0];assert(hook.effect==1&&hook.type==4&&hook.mode==5);Unit owner,target;removed.caster=&owner;removed.target=&target;for(unsigned mode:{1u,4u,5u}){removed.HandleRemove(&aura.effect,mode);assert(owner.last==1234);}assert(owner.calls==3);
 spell_dummyfix_warlock_soul_siphoner share;share.Register();assert(share.AfterHit.records.size()==1);share.original=&owner;share.caster=&target;share.hit=&owner;share.heal=100;share.HandleAfterHit();assert(owner.calls==3&&target.calls==0);owner.auras.insert(SOUL_SIPHONER);share.HandleAfterHit();assert(owner.calls==3);share.original=nullptr;share.caster=nullptr;share.HandleAfterHit();share.caster=&owner;owner.player=false;share.HandleAfterHit();owner.player=true;share.hit=&target;share.HandleAfterHit();share.hit=&owner;share.heal=0;share.HandleAfterHit();assert(owner.calls==3);
 Unit a,b,c,d,dead,far,othermap;a.health=10;b.health=20;c.health=30;d.health=40;dead.alive=false;far.distance=41;othermap.sameMap=false;GroupReference refs[]={{&d},{&c},{&a},{&b},{&dead},{&far},{&othermap},{&owner}};for(unsigned i=0;i<7;++i)refs[i].following=&refs[i+1];Group group{&refs[0]};owner.group=&group;share.heal=100;share.HandleAfterHit();assert(a.calls==1&&b.calls==1&&c.calls==1&&!d.calls&&!dead.calls&&!far.calls&&!othermap.calls&&owner.calls==3);share.hit=&a;share.HandleAfterHit();assert(a.calls==1&&b.calls==1&&c.calls==1);}
