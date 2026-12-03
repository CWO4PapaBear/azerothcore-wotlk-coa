#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include "Area52MissileBarrageRules.h"
using uint32=std::uint32_t;using int32=std::int32_t;using SpellModOp=int;
enum{SPELLMOD_CHANCE_OF_SUCCESS,SPELLMOD_CASTING_TIME,SPELLMOD_COST,SPELLMOD_CRITICAL_CHANCE,SPELLMOD_THREAT,SPELLMOD_RANGE,SPELLMOD_GLOBAL_COOLDOWN,SPELLMOD_DAMAGE,SPELLMOD_DOT,SPELLMOD_RADIUS,SPELLMOD_EFFECT1,SPELLMOD_DURATION,SPELLMOD_COOLDOWN};
constexpr int SPELLMOD_FLAT=0,SPELLMOD_PCT=1,SPELL_DIRECT_DAMAGE=0,CREATURE_TYPE_DEMON=3,SPELL_DAMAGE_CLASS_MELEE=1,CLASS_SON_OF_ARUGAL=99,PROC_EX_CRITICAL_HIT=2,PROC_ATTR_REDUCE_PROC_60=1;
struct Player;struct Unit;struct Aura;struct SpellModifier;
struct flag96{uint32 a=0,b=0,c=0;uint32 operator[](unsigned i)const{return i==0?a:i==1?b:c;}explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 x)const{return {a&x.a,b&x.b,c&x.c};}};
struct SpellInfo{uint32 Id=0,SpellFamilyName=3;flag96 SpellFamilyFlags{0,0,512};float ProcChance=0;int DmgClass=0;struct CastTimeRecord{int CastTime=1500;};CastTimeRecord* CastTimeEntry=nullptr;bool IsRangedWeaponSpell()const{return false;}bool IsAffected(uint32,flag96 const&)const;};
struct Spell{Unit* caster=nullptr;SpellInfo info;Unit* GetCaster(){return caster;}bool IsTriggered(){return false;}SpellInfo const* GetSpellInfo(){return &info;}int GetScriptValue(uint32){return 0;}bool WasStationaryDuringCast(){return false;}};
struct DamageInfo{uint32 amount=10;uint32 GetDamage()const{return amount;}int GetDamageType()const{return 0;}int GetAttackType()const{return 0;}};
struct ProcEventInfo{Player* actor=nullptr;SpellInfo* info=nullptr;DamageInfo damage;Player* GetActor(){return actor;}SpellInfo const* GetSpellInfo(){return info;}DamageInfo const* GetDamageInfo(){return &damage;}void* GetHealInfo(){return nullptr;}uint32 GetHitMask(){return 0;}Spell* GetProcSpell(){return nullptr;}};
struct SpellProcEntry{float Chance=100,ProcsPerMinute=0;uint32 AttributesMask=0;};
struct Unit{virtual ~Unit()=default;virtual bool HasAura(uint32){return false;}virtual Player* ToPlayer(){return nullptr;}virtual Player* GetSpellModOwner(){return nullptr;}uint32 GetAttackTime(int){return 2000;}float GetPPMProcChance(uint32,float,SpellInfo const*){return 0;}bool HealthBelowPct(int)const{return false;}bool IsPlayer()const{return true;}};
struct Pet:Unit{bool IsAlive(){return true;}bool IsInWorld(){return true;}int GetCreatureType(){return CREATURE_TYPE_DEMON;}};
struct Aura{Player* caster=nullptr;uint32 id=0;SpellInfo info;Unit* GetCaster()const;uint32 GetId()const{return id;}SpellInfo const* GetSpellInfo()const{return &info;}bool IsUsingCharges()const{return false;}uint32 GetStackAmount()const{return 1;}float CalcProcChance(SpellProcEntry const&,ProcEventInfo&)const;};
struct SpellModifier{uint32 spellId=944404;int op=SPELLMOD_CHANCE_OF_SUCCESS,type=SPELLMOD_FLAT,value=0;uint32 family=3;flag96 mask{0,0,512};Aura* ownerAura=nullptr;};
struct Manager{std::map<uint32,SpellInfo> infos;SpellInfo const* GetSpellInfo(uint32 id){auto i=infos.find(id);return i==infos.end()?nullptr:&i->second;}}manager;Manager* sSpellMgr=&manager;
struct Player:Unit{bool area=true;uint32 level=80;std::set<uint32> auras,active,grants;std::map<int,std::vector<SpellModifier*>>m_spellMods;Spell* m_spellModTakingSpell=nullptr;uint32 applications=0;Player* ToPlayer()override{return this;}Player* GetSpellModOwner()override{return this;}bool HasAura(uint32 id){return auras.count(id);}bool HasActiveSpell(uint32 id){return active.count(id);}bool MatchesSpellInteraction(uint32 id,uint32 root){return id==root;}uint32 GetLevel(){return level;}Pet* GetPet(){return nullptr;}int getClass(){return 0;}void ApplyModToSpell(SpellModifier*,Spell*){++applications;}bool HasSpellModApplied(SpellModifier*,Spell*){return true;}bool IsAffectedBySpellmod(SpellInfo const*,SpellModifier*,Spell*);template<class T>void ApplyTargetedSpellModTrackingDamage(uint32,SpellModOp,T&,Spell*,bool,float*,Unit const*);void ApplySpellMod(uint32 id,SpellModOp op,float& chance){ApplyTargetedSpellModTrackingDamage(id,op,chance,nullptr,false,nullptr,nullptr);}};
Unit* Aura::GetCaster()const{return caster;}
namespace AscensionFreePick{bool Applies(Player const* p){return p&&p->area;}float LoneWolfDamageMultiplier(Player*,SpellInfo const*){return 1;}}
namespace AscensionMysticEnchant{bool GrantsActive(Player* p,uint32 id){return p&&p->grants.count(id);}}
namespace Area52Steward{@TIMING@}
namespace AscensionBloodmage{enum Empowerment{None,Mend,CrimsonTide,Fleshcraft,Apotheosis,AnimatedBlood,Transfusion};constexpr uint32 PooledVitalityTalent=1;Empowerment GetEmpowerment(uint32){return None;}}
bool AuraAlsoModifiesCastingTime(Aura const*){return false;}
template<class T,class U>T CalculatePct(T base,U percent){return T(base*static_cast<float>(percent)/100.f);}
@FAMILY@
bool Player::IsAffectedBySpellmod(SpellInfo const* spellInfo,SpellModifier* mod,Spell*){
@TIMING_GUARD@
 return spellInfo->IsAffected(mod->family,mod->mask);
}
@APPLY@
@CHANCE@
bool roll_chance_i(int){return true;}
struct MissileAdmission{Player* target;uint32 id;Unit* GetTarget(){return target;}uint32 GetId(){return id;}
@CHECK@
};
int main(){
 std::array<uint32,3> ranks{44404,54486,54488};std::array<int,3> ordinary{7,14,20},enhanced{14,27,40},orb{33,66,100};
 for(int i=0;i<3;++i){SpellInfo info;info.Id=ranks[i];info.ProcChance=ordinary[i];manager.infos.emplace(info.Id,info);info.Id=854480+i;info.ProcChance=enhanced[i];manager.infos.emplace(info.Id,info);info.Id=854489+i;info.ProcChance=orb[i];manager.infos.emplace(info.Id,info);}
 for(int rank=0;rank<3;++rank)for(int copies=0;copies<=3;++copies)for(int category=0;category<3;++category){Player p;p.active.insert(ranks[rank]);p.auras.insert(ranks[rank]);SpellModifier me;me.value=5*copies;p.m_spellMods[SPELLMOD_CHANCE_OF_SUCCESS].push_back(&me);Aura aura;aura.caster=&p;aura.id=ranks[rank];SpellInfo eventSpell;eventSpell.Id=category==0?133:category==1?2912:955034;ProcEventInfo event{&p,&eventSpell,{}};SpellProcEntry proc;
 float base=category==0?ordinary[rank]:category==1?enhanced[rank]:orb[rank];assert(aura.CalcProcChance(proc,event)==base+5*copies);assert(p.applications==1);
 SpellModifier timing;timing.spellId=944403;timing.value=100;p.grants.insert(944401);p.auras.insert(944403);assert(aura.CalcProcChance(proc,event)==(rank==2?100:base+5*copies));float tooltip=base;p.ApplySpellMod(ranks[rank],SPELLMOD_CHANCE_OF_SUCCESS,tooltip);assert(tooltip==base+5*copies);p.auras.insert(944402);assert(aura.CalcProcChance(proc,event)==base+5*copies);p.auras.erase(944402);p.active.erase(ranks[rank]);assert(aura.CalcProcChance(proc,event)==base+5*copies);
 p.area=false;p.m_spellMods.clear();assert(aura.CalcProcChance(proc,event)==100);
 }

 struct Scalar{uint32 id,family;int op,type,amount;float base;flag96 mask,target;};
 for(Scalar c:std::array<Scalar,6>{{{916821,7,SPELLMOD_CRITICAL_CHANCE,SPELLMOD_FLAT,4,10,{2,0,0},{2,0,0}},{916821,7,SPELLMOD_DAMAGE,SPELLMOD_PCT,4,100,{2,0,0},{2,0,0}},{916821,7,SPELLMOD_DOT,SPELLMOD_PCT,4,100,{2,0,0},{2,0,0}},{916896,7,SPELLMOD_DAMAGE,SPELLMOD_PCT,2,100,{7,0,524288},{2,0,0}},{916896,7,SPELLMOD_DOT,SPELLMOD_PCT,2,100,{3,0,0},{2,0,0}},{965365,3,SPELLMOD_DAMAGE,SPELLMOD_PCT,2,100,{538968064,32768,0},{2097152,0,0}}}}){
  for(int copies=0;copies<=3;++copies){Player p;SpellInfo info;info.Id=123;info.SpellFamilyName=c.family;info.SpellFamilyFlags=c.target;manager.infos[123]=info;SpellModifier mod;mod.spellId=c.id;mod.family=c.family;mod.op=c.op;mod.type=c.type;mod.value=c.amount*copies;mod.mask=c.mask;p.m_spellMods[c.op].push_back(&mod);float value=c.base;p.ApplySpellMod(123,c.op,value);float expected=c.type==SPELLMOD_FLAT?c.base+mod.value:c.base*(1.f+mod.value/100.f);assert(std::fabs(value-expected)<.0001f);manager.infos[123].SpellFamilyName=99;value=c.base;p.ApplySpellMod(123,c.op,value);assert(value==c.base);}
 }
 {Player actor,foreign;MissileAdmission gate{&actor,54488};SpellInfo spell;ProcEventInfo event{&actor,&spell,{}};for(auto root:Area52MissileBarrage::OrdinaryRoots){spell.Id=root;event.damage.amount=0;assert(gate.CheckProc(event));}for(auto root:Area52MissileBarrage::EnhancedRoots){spell.Id=root;assert(gate.CheckProc(event));}for(uint32 hit:{955034u,955048u,955049u,955050u,955051u,955052u,955053u}){spell.Id=hit;event.damage.amount=0;assert(!gate.CheckProc(event));event.damage.amount=1;assert(gate.CheckProc(event));}event.actor=&foreign;assert(!gate.CheckProc(event));event.actor=&actor;spell.Id=999;assert(!gate.CheckProc(event));event.info=nullptr;assert(!gate.CheckProc(event));}
 Player p;Aura aura;aura.caster=&p;aura.id=54488;SpellInfo payload;payload.Id=955034;ProcEventInfo event{&p,&payload,{}};SpellProcEntry proc;for(uint32 id:{955034u,955048u,955049u,955050u,955051u,955052u,955053u}){payload.Id=id;assert(aura.CalcProcChance(proc,event)==100);}payload.Id=955032;assert(Area52MissileBarrage::ChanceSource(54488,[](uint32){return false;},payload.Id)==0);
}
