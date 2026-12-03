#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using int64=int64_t;
struct flag96{std::array<uint32,3> v;flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}bool any()const{return v[0]||v[1]||v[2];}bool overlaps(flag96 b)const{return (v[0]&b.v[0])||(v[1]&b.v[1])||(v[2]&b.v[2]);}};
constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,BASE_ATTACK=0,SPELLFAMILY_PALADIN=10,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,PROC_ATTR_REQ_EXP_OR_HONOR=1,PROC_ATTR_REQ_MANA_COST=2,PROC_FLAG_KILLED=1,PROC_FLAG_KILL=2,PROC_FLAG_DEATH=1u<<20,SPELL_PROC_FLAG_MASK=65536,PERIODIC_PROC_FLAG_MASK=262144,REQ_SPELL_PHASE_PROC_FLAG_MASK=65536,TAKEN_HIT_PROC_FLAG_MASK=131072,DONE_HIT_PROC_FLAG_MASK=65536,PROC_SPELL_PHASE_CAST=1,PROC_HIT_NORMAL=1,PROC_HIT_CRITICAL=2,PROC_HIT_ABSORB=1024;
struct SpellEffectInfo{unsigned MiscValue=48505,MiscValueB=0;};
struct SpellInfo{uint32 Id=0,family=7,ManaCost=1,ManaCostPercentage=0;flag96 mask;SpellEffectInfo Effects[3];bool IsAffected(uint32 fam,flag96 flags)const{return (!fam||fam==family)&&(!flags.any()||flags.overlaps(mask));}};
struct Player{bool area=true;uint32 replacement=0;uint32 GetTemporarySpellReplacement(uint32 id){return replacement?replacement:id;}std::map<uint32,std::vector<uint32>> origins;std::map<uint32,uint32> cooldown;int changes=0,resets=0;Player* ToPlayer(){return this;}Player const* ToPlayer()const{return this;}bool isHonorOrXPTarget(Player*){return true;}bool IsValidAttackTarget(Player*){return true;}float GetExactDist(Player*){return 30;}std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto i=origins.find(id);return i==origins.end()?std::vector<uint32>{}:i->second;}bool MatchesSpellInteraction(uint32 a,uint32 b)const{return a==b;}uint32 GetSpellCooldownDelay(uint32 id){return cooldown[id];}void ModifySpellCooldown(uint32 id,int32 delta){cooldown[id]+=delta;++changes;}};
using Unit=Player;
namespace AscensionFreePick{bool Enabled(){return true;}bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool DefiasPistolProcEligible(Player const*,uint32){return false;}}
struct DamageInfo{uint32 GetDamage()const{return 100;}uint32 GetAttackType()const{return 0;}uint32 GetSchoolMask()const{return 8;}uint32 GetDamageType()const{return 1;}};
struct SpellProcEntry{uint32 ProcFlags=65536,AttributesMask=0,SchoolMask=0,SpellFamilyName=7;flag96 SpellFamilyMask;uint32 SpellTypeMask=1,SpellPhaseMask=1,HitMask=0;};
struct ProcEventInfo{Player* actor;SpellInfo* spell;uint32 type=65536,school=64,spelltype=1,phase=1,hit=1;DamageInfo damage;Player* GetActor(){return actor;}Player* GetActionTarget(){return actor;}DamageInfo const* GetDamageInfo(){return &damage;}SpellInfo const* GetSpellInfo(){return spell;}uint32 GetTypeMask(){return type;}uint32 GetSchoolMask(){return school;}uint32 GetSpellTypeMask(){return spelltype;}uint32 GetSpellPhaseMask(){return phase;}uint32 GetHitMask(){return hit;}};
struct SpellMgr{std::map<uint32,SpellInfo> spells;std::map<uint32,uint32> next;SpellProcEntry const* GetSpellProcEntry(uint32)const{return nullptr;}SpellInfo const* GetSpellInfo(uint32 id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id==53199||id==53200||id==53201?48505:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;};
SpellMgr mgr;SpellMgr* sSpellMgr=&mgr;
void ResetAscensionCooldown(Player*p,uint32 id,bool){p->cooldown[id]=0;++p->resets;}
@PROC@
@RANK@
@CHAIN@
using SpellEffIndex=unsigned;constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1;
bool ReduceArea52EldritchWrathCooldown(Player*,int32){return false;}
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;int damage=-3000;void EffectAscensionModifyCooldown(SpellEffIndex);};
@EFFECT@
int main(){Player p;SpellInfo starsurge{78674,7,1,0,{0,0,524288}},replacement{900001,3,1,0,{}};mgr.spells[78674]=starsurge;SpellProcEntry proc;proc.ProcFlags=65536;proc.SpellFamilyName=7;proc.SpellFamilyMask={0,0,524288};proc.SpellTypeMask=0;proc.SpellPhaseMask=1;ProcEventInfo event{&p,&starsurge};assert(mgr.CanSpellTriggerProcOnEvent(proc,event));event.phase=2;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));event.phase=1;event.spell=&replacement;p.origins[900001]={78674};assert(mgr.CanSpellTriggerProcOnEvent(proc,event));p.origins.clear();assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
mgr.next={{48505,53199},{53199,53200},{53200,53201},{53201,0}};p.cooldown={{48505,0},{53199,9000},{53200,2000},{53201,12000}};SpellInfo helper;helper.Id=984420;helper.Effects[0].MiscValue=48505;Spell effect{1,&p,&p,&helper,-3000};effect.EffectAscensionModifyCooldown(0);assert(p.cooldown[48505]==0&&p.cooldown[53199]==6000&&p.cooldown[53200]==0&&p.cooldown[53201]==9000);
p.replacement=900002;p.cooldown[900002]=10000;effect.EffectAscensionModifyCooldown(0);assert(p.cooldown[900002]==7000);p.replacement=0;effect.unitTarget=nullptr;p.cooldown[53201]=10000;effect.EffectAscensionModifyCooldown(0);assert(p.cooldown[53201]==7000);effect.effectHandleMode=0;effect.EffectAscensionModifyCooldown(0);assert(p.cooldown[53201]==7000);effect.effectHandleMode=1;effect.m_caster=nullptr;effect.EffectAscensionModifyCooldown(0);
for(unsigned id:{284650u,284677u,284664u}){helper.Effects[0].MiscValue=id;p.cooldown[id]=10000;effect.unitTarget=&p;effect.EffectAscensionModifyCooldown(0);assert(p.cooldown[id]==7000);}
}
