#include <algorithm>
#include <cassert>
#include <cstdint>
#include <list>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using SpellSchoolMask=unsigned;
enum{SPELL_AURA_SCHOOL_HEAL_ABSORB=301,CLASS_NECROMANCER=13,EFFECT_0=0,SPELLVALUE_BASE_POINT0=0,AURA_REMOVE_BY_ENEMY_SPELL=1,SMSG_SPELLHEALLOG=1,PROC_HIT_CRITICAL=2,PROC_HIT_NORMAL=1,PROC_EX_NO_OVERHEAL=4,RATE_THREAT_HEALING=0,CLASS_PALADIN=2};
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
struct Unit;struct AuraEffect;
struct SpellInfo{unsigned Id=635,SchoolMask=2;unsigned GetSchoolMask()const{return SchoolMask;}};
@HEALINFO@
struct Aura{Unit*owner=nullptr;AuraEffect*effect=nullptr;void Remove(unsigned);};
struct AuraEffect{unsigned id=999;int amount=0,misc=2;Aura aura;unsigned GetId()const{return id;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}void SetAmount(int n){amount=n;}Aura*GetBase(){return &aura;}};
using AuraEffectList=std::list<AuraEffect*>;
struct Map{bool enabled=true;bool IsCombatLoggingEnabled(){return enabled;}};
struct WorldPacket{std::vector<unsigned>values;WorldPacket(unsigned,unsigned){}template<class T>WorldPacket&operator<<(T n){values.push_back(unsigned(n));return *this;}};
struct Threat{float value=0;void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*){value=n;}};
struct Unit{unsigned id=1,health=0,maximum=10000,klass=2,m_removedAurasCount=0;bool realm=true;AuraEffectList effects;Threat threat;Map map;std::vector<unsigned>packet;unsigned procCalls=0,procHeal=0,procBefore=0,procAbsorb=0,procEffective=0,procMask=0;static void CalcHealAbsorb(HealInfo&);int32 HealBySpell(HealInfo&,bool);void SendHealSpellLog(HealInfo const&,bool);Unit*ToPlayer(){return this;}unsigned GetMaxHealth(){return maximum;}unsigned getClass(){return klass;}AuraEffect const*GetAuraEffect(unsigned,unsigned){return nullptr;}AuraEffectList const&GetAuraEffectsByType(unsigned){return effects;}void CastCustomSpell(unsigned,unsigned,int,Unit*,bool){}unsigned GetGUID(){return id;}unsigned GetPackGUID(){return id;}Map*FindMap(){return &map;}void SendMessageToSet(WorldPacket*p,bool){packet=p->values;}bool IsClass(unsigned n){return klass==n;}Threat&GetThreatMgr(){return threat;}static int32 DealHeal(Unit*,Unit*t,unsigned amount){unsigned gain=std::min(amount,t->maximum-t->health);t->health+=gain;return gain;}static unsigned SpellCriticalHealingBonus(Unit const*,SpellInfo const*,unsigned amount,Unit const*){return amount*3/2;}static void ProcSkillsAndAuras(Unit*c,Unit*,unsigned,unsigned,unsigned mask,unsigned,unsigned,SpellInfo const*,SpellInfo const*,int,void*,void*,HealInfo*h){++c->procCalls;c->procHeal=h->GetHeal();c->procBefore=h->GetHealBeforeTakenMods();c->procAbsorb=h->GetAbsorb();c->procEffective=h->GetEffectiveHeal();c->procMask=mask;}};
void Aura::Remove(unsigned){owner->effects.remove(effect);++owner->m_removedAurasCount;}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
namespace LocalLevelScaling{unsigned HealReceivedFor(Unit*,Unit*,SpellInfo const*,unsigned n){return n;}}
struct Scripts{unsigned logCalls=0,logged=0,over=0,absorb=0;bool crit=false;void OnBeforeHealAbsorb(HealInfo&){}void ModifyHealReceived(Unit*,Unit*,unsigned&,SpellInfo const*,Unit*){}void OnCombatLogHeal(Map*,Unit*,unsigned,Unit*,unsigned,bool,unsigned n,unsigned o,unsigned a,bool c){++logCalls;logged=n;over=o;absorb=a;crit=c;}}scripts,*sScriptMgr=&scripts;
struct World{float getRate(unsigned){return .5f;}}world,*sWorld=&world;
@ABSORB@
@PACKET@
@DELIVERY@
struct Target{bool crit=false;int damageBeforeTakenMods=-800;};
struct Value{bool ForcedCritResult=false;};
struct Spell{int m_healing=1000,m_scriptHealingIncludingOverheal=0;unsigned m_procEx=0,m_attackType=0;SpellInfo*m_spellInfo;struct{SpellInfo const*spellInfo=nullptr;int effectIndex=0;}m_triggeredByAuraSpell;Value value;Value*GetSpellValue(){return &value;}void Hit(Unit*caster,Unit*unitTarget,Target*target,bool canEffectTrigger){unsigned procAttacker=1,procVictim=2;@HIT@}};
int main(){
 for(bool crit:{false,true})for(bool trigger:{false,true})for(unsigned missing:{0u,100u,5000u})for(unsigned absorb:{0u,200u,2000u}){
 Unit caster,target;caster.id=7;target.id=8;target.health=target.maximum-missing;AuraEffect a,b;a.amount=int(absorb);a.aura={&target,&a};b.amount=999;b.misc=4;b.aura={&target,&b};target.effects={&a,&b};SpellInfo info;Spell spell;spell.m_spellInfo=&info;Target hit{crit,-800};unsigned resolved=crit?1500:1000,absorbed=std::min(absorb,resolved),healing=resolved-absorbed,gain=std::min(healing,missing);spell.Hit(&caster,&target,&hit,trigger);
 assert(target.health==10000-missing+gain&&spell.m_healing==int(gain)&&spell.m_scriptHealingIncludingOverheal==int(healing));assert(a.amount==int(absorb-absorbed)&&b.amount==999);assert(target.effects.size()==(absorb<=resolved?1u:2u));assert(caster.packet==std::vector<unsigned>({8,7,635,healing,healing-gain,absorbed,unsigned(crit),0}));assert(scripts.logged==healing&&scripts.over==healing-gain&&scripts.absorb==absorbed&&scripts.crit==crit);assert(target.threat.value==gain*.25f);assert(caster.procCalls==unsigned(trigger));if(trigger){assert(caster.procHeal==healing&&caster.procBefore==(crit?1200u:800u)&&caster.procAbsorb==absorbed&&caster.procEffective==gain);assert(caster.procMask==unsigned((crit?PROC_HIT_CRITICAL:PROC_HIT_NORMAL)|(gain?PROC_EX_NO_OVERHEAL:0)));}
 }
 Unit caster,target;SpellInfo info;Spell spell;spell.m_spellInfo=&info;spell.value.ForcedCritResult=true;Target hit;hit.damageBeforeTakenMods=0;spell.Hit(&caster,&target,&hit,true);assert(caster.procHeal==1000&&caster.procBefore==1000&&(caster.procMask&PROC_HIT_CRITICAL)&&caster.packet[6]==1);
 caster.klass=1;target.health=0;spell.m_healing=1000;spell.Hit(&caster,&target,&hit,true);assert(target.threat.value==500);
 unsigned calls=caster.procCalls;spell.m_healing=0;spell.Hit(&caster,&target,&hit,true);assert(caster.procCalls==calls);
 HealInfo empty(&caster,&target,0,&info,2);Unit::CalcHealAbsorb(empty);assert(empty.GetAbsorb()==0);
}
