#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <list>
#include <map>
#include <memory>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=uint32;
constexpr int MAX_SPELL_EFFECTS=3,MINUTE=60,IN_MILLISECONDS=1000,SPELL_ATTR7_DISPEL_REMOVES_CHARGES=1024,AURA_REMOVE_BY_ENEMY_SPELL=1;
struct SpellInfo{uint32 Id=100;bool charge=false,single=false;bool HasAttribute(int)const{return charge;}};
struct AuraEffect{int32 base=0,amount=0;bool recalc=false;int resets=0;int32 GetBaseAmount()const{return base;}int32 GetAmount()const{return amount;}bool CanBeRecalculated()const{return recalc;}void ResetPeriodic(bool reset){assert(reset);++resets;}};
struct Unit;
struct Aura{
 SpellInfo const* info;Unit* caster;ObjectGuid casterGuid;uint8 mask=5;std::array<AuraEffect,3> effects{};int duration=200000,maxDuration=300000,charges=3,stacks=3;bool single=false,applied=false;int reason=0;uint8 loadedRecalc=0;
 Aura(SpellInfo const* i,Unit* c,ObjectGuid g):info(i),caster(c),casterGuid(g),single(i->single){}
 AuraEffect* GetEffect(uint8 i){return mask&(1<<i)?&effects[i]:nullptr;}Unit* GetCaster(){return caster;}ObjectGuid GetCasterGUID(){return casterGuid;}uint32 GetId(){return info->Id;}SpellInfo const* GetSpellInfo(){return info;}
 int GetDuration(){return duration;}int GetMaxDuration(){return maxDuration;}int GetCharges(){return charges;}bool IsPermanent(){return duration<0;}bool IsSingleTarget(){return single;}void SetIsSingleTarget(bool b){single=b;}void UnregisterSingleTarget();
 void ModCharges(int n,int r=0){charges+=n;reason=r;}void ModStackAmount(int n,int r=0){stacks+=n;reason=r;}void SetDuration(int n){duration=n;}
 void SetLoadedState(int max,int dur,int ch,int st,uint8 recalc,int32* amounts){maxDuration=max;duration=dur;charges=ch;stacks=st;loadedRecalc=recalc;for(int i=0;i<3;++i)if(GetEffect(i))effects[i].amount=amounts[i];}
 void ApplyForTargets(){applied=true;}
 static Aura* TryRefreshStackOrCreate(SpellInfo const*,uint8,Unit*,Unit*,int32*,void*,ObjectGuid);
};
struct Unit{
 using AuraMap=std::multimap<uint32,Aura*>;using AuraMapBoundsNonConst=std::pair<AuraMap::iterator,AuraMap::iterator>;
 AuraMap m_ownedAuras;std::vector<std::unique_ptr<Aura>> allocated;std::list<Aura*> singleAuras;ObjectGuid guid;bool failCreate=false;explicit Unit(ObjectGuid g):guid(g){}
 ObjectGuid GetGUID(){return guid;}auto& GetSingleCastAuras(){return singleAuras;}Aura* GetAura(uint32 id,ObjectGuid caster=0){auto [a,b]=m_ownedAuras.equal_range(id);for(;a!=b;++a)if(!caster||a->second->casterGuid==caster)return a->second;return nullptr;}
 void RemoveAurasDueToSpellBySteal(uint32,ObjectGuid,Unit*);
};
void Aura::UnregisterSingleTarget(){single=false;if(caster)caster->singleAuras.remove(this);}
Aura* Aura::TryRefreshStackOrCreate(SpellInfo const* info,uint8 mask,Unit* owner,Unit*,int32* base,void*,ObjectGuid caster){
 if(owner->failCreate)return nullptr;

 Aura* a=owner->GetAura(info->Id,caster);if(a)a->ModStackAmount(1);else{owner->allocated.push_back(std::make_unique<Aura>(info,owner,caster));a=owner->allocated.back().get();owner->m_ownedAuras.emplace(info->Id,a);if(a->single)owner->singleAuras.push_back(a);}
 a->mask=mask;for(int i=0;i<3;++i)a->effects[i].base=base[i];return a;
}
@TRANSFER@
int main(){
 for(bool charge:{false,true})for(int duration:{5000,200000,-1}){
  SpellInfo info;info.charge=charge;info.single=true;Unit original(7),victim(8),stealer(9);Aura source(&info,&original,7);source.duration=duration;source.effects[0]={11,111,true,0};source.effects[2]={33,333,false,0};victim.m_ownedAuras.emplace(info.Id,&source);original.singleAuras.push_back(&source);
  victim.RemoveAurasDueToSpellBySteal(info.Id,99,&stealer);assert(stealer.m_ownedAuras.empty());
  victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);Aura* a=stealer.GetAura(info.Id,9);assert(a&&a->caster==&stealer&&a->casterGuid==9&&a->applied);assert(a->duration==(duration==5000?5000:120000)&&a->maxDuration==300000);assert(a->mask==5&&!a->GetEffect(1)&&a->loadedRecalc==1);assert(a->effects[0].base==11&&a->effects[0].amount==111&&a->effects[2].base==33&&a->effects[2].amount==333);assert(a->effects[0].resets==1&&a->effects[2].resets==1);assert(!a->single&&stealer.singleAuras.empty()&&source.single&&original.singleAuras.size()==1);assert(a->charges==(charge?1:3)&&a->stacks==1);assert(source.charges==(charge?2:3)&&source.stacks==(charge?3:2)&&source.reason==AURA_REMOVE_BY_ENEMY_SPELL);
 }

 for(bool charge:{false,true}){SpellInfo info;info.charge=charge;Unit original(7),victim(8),stealer(9);Aura source(&info,&original,7),old(&info,&original,7);victim.m_ownedAuras.emplace(info.Id,&source);stealer.m_ownedAuras.emplace(info.Id,&old);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);assert(old.duration==120000&&old.charges==(charge?4:3)&&old.stacks==(charge?3:4));}

 for(int duration:{250000,-1}){SpellInfo info;Unit original(7),victim(8),stealer(9);Aura source(&info,&original,7),old(&info,&stealer,9);old.duration=duration;victim.m_ownedAuras.emplace(info.Id,&source);stealer.m_ownedAuras.emplace(info.Id,&old);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);assert(old.duration==duration&&old.stacks==3&&source.stacks==2);}

 {SpellInfo info;info.charge=true;Unit original(7),victim(8),stealer(9);Aura source(&info,&original,7);victim.m_ownedAuras.emplace(info.Id,&source);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);auto a=stealer.GetAura(info.Id,9);std::cout<<"DIAGNOSTIC second charged steal: remaining source="<<source.charges<<", received="<<a->charges<<" (source-caster lookup differs from created stealer ownership)\n";}
}
