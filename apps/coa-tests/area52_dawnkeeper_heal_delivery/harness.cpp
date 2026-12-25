#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <initializer_list>
#include <map>
#include <vector>
#include <string>
using uint32=std::uint32_t;using int32=std::int32_t;using uint64=std::uint64_t;
enum{SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_AURA_MOD_CRIT_PERCENT_VERSUS=1,SPELLMOD_CRIT_DAMAGE_BONUS=1,SPELLMOD_CRIT_HEALING_BONUS=2,SPELL_AURA_MOD_CRITICAL_HEALING_AMOUNT=50,SPELL_AURA_MOD_HEALING_DONE_PERCENT=136,SPELL_SCHOOL_MASK_HOLY=2,SPELL_ATTR2_NO_TARGET_PER_SECOND_COST=1,SPELL_AURA_OBS_MOD_HEALTH=20,SPELL_AURA_MOD_HEALING_PCT=118,SPELL_AURA_MOD_HOT_PCT=283,SPELLFAMILY_WARLOCK=5,SPELL_AURA_ADD_PCT_MODIFIER=108,DYNOBJ_AURA_TYPE=1,UNIT_AURA_TYPE=0,DOT=1,RATE_THREAT_HEALING=0,CLASS_PALADIN=2,BASE_ATTACK=0,MELEE_HIT_NORMAL=0,SELF_DAMAGE=1,PROC_FLAG_DONE_PERIODIC=262144,PROC_FLAG_TAKEN_PERIODIC=524288,PROC_EX_CRITICAL_HIT=2,PROC_EX_NORMAL_HIT=1,PROC_EX_INTERNAL_HOT=0x10000000,PROC_EX_ABSORB=1024,EFFECT_0=0,EFFECT_2=2,SPELL_PALADIN_SACRED_SHIELD=53601,SPELL_PALADIN_T9_HOLY_4P_BONUS=67191,SPELL_PALADIN_FLASH_OF_LIGHT_PROC=66922,SPELLVALUE_BASE_POINT0=0};
#define LOG_DEBUG(...) ((void)0)
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
template<class A,class B>void AddPct(A&a,B b){a+=CalculatePct(a,b);}
struct Unit;struct AuraEffect;
struct SpellInfo{unsigned Id=139,DmgClass=0,School=2,SpellFamilyName=6,SpellIconID=0,ManaPerSecond=0,SpellFamilyFlags[3]{};bool AscensionInheritsResolvedAmount=false;int duration=12000;struct Effect{int amount=100;int CalcValue()const{return amount;}}Effects[3];unsigned GetSchoolMask()const{return School;}bool HasAttribute(unsigned)const{return false;}int GetMaxDuration()const{return duration;}};
struct Guid{std::string ToString()const{return "test";}};
struct Aura{unsigned type=0,stack=1;bool permanent=false,item=false;unsigned GetType()const{return type;}bool IsPermanent()const{return permanent;}unsigned GetStackAmount()const{return stack;}bool GetCastItemGUID()const{return item;}};
struct HealInfo{Unit*caster,*target;unsigned amount,effective=0,absorb=0;SpellInfo const*info;HealInfo(Unit*c,Unit*t,unsigned n,SpellInfo const*i,unsigned):caster(c),target(t),amount(n),info(i){}unsigned GetHeal()const{return amount;}unsigned GetAbsorb()const{return absorb;}unsigned GetEffectiveHeal()const{return effective;}void SetEffectiveHeal(unsigned n){effective=n;}};
struct SpellPeriodicAuraLogInfo{unsigned heal,over,absorb;bool crit;SpellPeriodicAuraLogInfo(AuraEffect const*,unsigned h,unsigned o,unsigned a,unsigned,float,bool c):heal(h),over(o),absorb(a),crit(c){}};
struct Threat{float amount=0;void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*){amount=n;}};
struct AI{void OnCalculatePeriodicTickReceived(unsigned&,Unit*){}};
struct CleanDamage{CleanDamage(unsigned,unsigned,unsigned,unsigned){}};
struct Unit{bool realm=true,alive=true,immune=false,paladin=false,shield=false;unsigned health=0,maximum=10000,absorption=0,calls=0,last=0,lastSpell=0,procMask=0,procFlags=0,procHeal=0;int periodicTaken=100;std::map<unsigned,std::vector<AuraEffect const*>>effects;Threat threat;SpellPeriodicAuraLogInfo const*unused=nullptr;unsigned logHeal=0,logOver=0,logAbsorb=0;bool logCrit=false;Unit*ToPlayer()const{return const_cast<Unit*>(this);}Unit*GetSpellModOwner()const{return nullptr;}void ApplySpellMod(unsigned,unsigned,int&){}unsigned GetCreatureTypeMask()const{return 1;}float GetTotalAuraMultiplierByMiscMask(unsigned,unsigned)const{return 1;}
 float GetTotalAuraMultiplier(unsigned,std::function<bool(AuraEffect const*)>const& = [](AuraEffect const*){return true;})const;
 static unsigned SpellCriticalHealingBonus(Unit const*,SpellInfo const*,unsigned,Unit const*);
 bool IsAlive()const{return alive;}bool IsFullHealth()const{return health==maximum;}bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*)const{return immune;}AuraEffect const*GetAuraEffect(unsigned,unsigned)const{return nullptr;}AuraEffect*GetAuraEffect(unsigned,unsigned,unsigned,unsigned){return nullptr;}int GetMaxNegativeAuraModifier(unsigned)const{return 0;}int GetMaxPositiveAuraModifier(unsigned)const{return 0;}unsigned GetCreateHealth()const{return maximum;}unsigned CountPctFromMaxHealth(int n)const{return maximum*n/100;}unsigned SpellHealingBonusDone(Unit*,SpellInfo const*,unsigned n,int,unsigned,float,unsigned){return n;}unsigned SpellHealingBonusTaken(Unit*,SpellInfo const*,unsigned n,int,unsigned){return n*periodicTaken/100;}AI*GetAI(){return nullptr;}Guid GetGUID()const{return {};}
 static void CalcHealAbsorb(HealInfo&h){h.absorb=std::min(h.amount,h.target->absorption);h.amount-=h.absorb;}static int DealHeal(Unit*,Unit*t,unsigned n){unsigned gain=std::min(n,t->maximum-t->health);t->health+=gain;return gain;}void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*p){logHeal=p->heal;logOver=p->over;logAbsorb=p->absorb;logCrit=p->crit;}bool IsClass(unsigned)const{return paladin;}Threat&GetThreatMgr(){return threat;}static void DealDamageMods(Unit*,unsigned&,unsigned*){}static void DealDamage(Unit*,Unit*,unsigned,CleanDamage*,unsigned,unsigned,SpellInfo const*,bool){}
 static void ProcSkillsAndAuras(Unit*c,Unit*,unsigned flags,unsigned,unsigned hit,unsigned,unsigned,SpellInfo const*,void*,unsigned,void*,void*,HealInfo*h){if(c){c->procFlags=flags;c->procMask=hit;c->procHeal=h->GetHeal();}}bool HasAura(unsigned id)const{return id==53601&&shield;}void CastCustomSpell(unsigned id,unsigned,int n,Unit*,bool,void*,AuraEffect const*){++calls;lastSpell=id;last=n;}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
namespace LocalLevelScaling{unsigned HealReceivedFor(Unit*,Unit*,SpellInfo const*,unsigned n){return n;}}
struct Scripts{void ModifyPeriodicDamageAurasTick(Unit*,Unit*,unsigned&,SpellInfo const*){}void ModifyHealReceived(Unit*,Unit*,unsigned&,SpellInfo const*){}}scripts,*sScriptMgr=&scripts;
struct World{float getRate(unsigned){return .5f;}}world,*sWorld=&world;
bool critical=false;bool roll_chance_f(float){return critical;}
struct AuraEffect{unsigned id=47586,type=8,index=0;int m_amount=100,misc=0;float crit=0;SpellInfo info;Aura aura;unsigned GetId()const{return id;}unsigned GetAuraType()const{return type;}int GetAmount()const{return m_amount;}int GetMiscValue()const{return misc;}unsigned GetEffIndex()const{return index;}SpellInfo const*GetSpellInfo()const{return &info;}Aura const*GetBase()const{return &aura;}float GetCritChance()const{return crit;}Guid GetCasterGUID()const{return {};}void SendTickImmune(Unit*,Unit*)const{}void HandlePeriodicHealAurasTick(Unit*,Unit*)const;};
float Unit::GetTotalAuraMultiplier(unsigned type,std::function<bool(AuraEffect const*)>const& predicate)const{float n=1;auto it=effects.find(type);if(it!=effects.end())for(auto*e:it->second)if(predicate(e))n*=1+e->GetAmount()/100.f;return n;}
@CRITICAL@
@PERIODIC@
struct ProcEventInfo{SpellInfo*info;HealInfo*heal;Unit*target;unsigned hit=2;SpellInfo const*GetSpellInfo(){return info;}HealInfo*GetHealInfo(){return heal;}Unit*GetActionTarget(){return target;}unsigned GetHitMask(){return hit;}};
struct Manager{SpellInfo helper;SpellInfo const*AssertSpellInfo(unsigned){return &helper;}}manager,*sSpellMgr=&manager;
struct Infusion{Unit*target;SpellInfo info;bool prevented=false;Unit*GetTarget(){return target;}SpellInfo const*GetSpellInfo(){return &info;}void PreventDefaultAction(){prevented=true;}@INFUSION@};
int main(){Unit caster,target;SpellInfo info;AuraEffect bonus;
for(unsigned rank=1;rank<=3;++rank)for(bool realm:{false,true})for(unsigned school:{1u,2u,4u,8u,16u,32u,64u,34u}){caster.realm=realm;info.School=school;bonus.id=rank==1?20359:rank==2?20360:20361;bonus.m_amount=5*rank;caster.effects[50]={&bonus};unsigned base=1500;unsigned expected=(!realm||(school&2))?unsigned(float(base)*(1+5*rank/100.f)):base;assert(Unit::SpellCriticalHealingBonus(&caster,&info,1000,&target)==expected);}
caster.effects.clear();caster.realm=true;
for(unsigned rank=1;rank<=5;++rank)for(bool realm:{false,true})for(unsigned school:{2u,8u,32u}){caster.realm=realm;bonus.id=rank==1?47586:rank==2?47587:rank==3?47588:rank==4?52802:52803;bonus.m_amount=rank;caster.effects[136]={&bonus};AuraEffect tick;tick.info.School=school;target.health=0;critical=false;tick.HandlePeriodicHealAurasTick(&target,&caster);unsigned expected=(!realm||school==2)?unsigned(100.f*(1+rank/100.f)):100;assert(target.logHeal==expected);assert(caster.procFlags==PROC_FLAG_DONE_PERIODIC&&(caster.procMask&PROC_EX_INTERNAL_HOT));}
caster.effects.clear();caster.realm=true;
AuraEffect tick;tick.m_amount=1000;target.health=9900;target.absorption=200;critical=true;tick.HandlePeriodicHealAurasTick(&target,&caster);assert(target.health==10000&&target.logHeal==1300&&target.logOver==1200&&target.logAbsorb==200&&target.logCrit);assert(caster.procMask&PROC_EX_CRITICAL_HIT);assert(target.threat.amount==50);target.absorption=0;critical=false;
bonus.id=999;bonus.m_amount=50;caster.effects[136]={&bonus};
for(unsigned id:{54203u,66922u})for(bool realm:{false,true}){caster.realm=realm;AuraEffect copied;copied.id=id;copied.m_amount=1000;target.health=0;copied.HandlePeriodicHealAurasTick(&target,&caster);assert(target.logHeal==(realm?1000u:1500u));}
caster.effects.clear();caster.realm=true;
Infusion infusion{&caster,{},false};AuraEffect trigger;SpellInfo flash;flash.SpellFamilyFlags[0]=0x40000000;flash.SpellIconID=242;HealInfo heal(&caster,&target,12000,&flash,2);ProcEventInfo event{&flash,&heal,&target};
for(int pct:{50,100}){infusion.info.Effects[2].amount=pct;target.shield=true;caster.calls=0;infusion.HandleProc(&trigger,event);assert(infusion.prevented&&caster.calls==1&&caster.lastSpell==66922&&caster.last==1000u*pct/100);target.shield=false;caster.calls=0;infusion.HandleProc(&trigger,event);assert(caster.calls==0);}
flash.SpellFamilyFlags[0]=0x200000;event.hit=1;infusion.prevented=false;infusion.HandleProc(&trigger,event);assert(infusion.prevented);event.hit=2;infusion.prevented=false;infusion.HandleProc(&trigger,event);assert(!infusion.prevented);
caster.effects.clear();caster.realm=true;@EARTHLIVING@
}
