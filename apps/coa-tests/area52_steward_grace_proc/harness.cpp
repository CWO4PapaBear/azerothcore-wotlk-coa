#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using int64=int64_t;
struct flag96{std::array<uint32,3> v;flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}bool any()const{return v[0]||v[1]||v[2];}bool overlaps(flag96 b)const{return (v[0]&b.v[0])||(v[1]&b.v[1])||(v[2]&b.v[2]);}};
constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,BASE_ATTACK=0,SPELLFAMILY_PALADIN=10,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,PROC_ATTR_REQ_EXP_OR_HONOR=1,PROC_ATTR_REQ_MANA_COST=2,PROC_FLAG_KILLED=1,PROC_FLAG_KILL=2,PROC_FLAG_DEATH=1u<<20,SPELL_PROC_FLAG_MASK=0x15510,PERIODIC_PROC_FLAG_MASK=262144,REQ_SPELL_PHASE_PROC_FLAG_MASK=0x15510,TAKEN_HIT_PROC_FLAG_MASK=131072,DONE_HIT_PROC_FLAG_MASK=0x15510,PROC_SPELL_PHASE_CAST=1,PROC_HIT_NORMAL=1,PROC_HIT_CRITICAL=2,PROC_HIT_ABSORB=1024;
constexpr unsigned SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1,SPELL_ATTR3_CAN_PROC_FROM_PROCS=2,SPELL_ATTR3_NOT_A_PROC=4,PROC_ATTR_TRIGGERED_CAN_PROC=16,PROC_ATTR_CANT_PROC_FROM_ITEM_CAST=32,PROC_ATTR_USE_STACKS_FOR_CHARGES=64,AUTO_ATTACK_PROC_FLAG_MASK=68;
struct SpellInfo{uint32 Id=0,family=7,ManaCost=1,ManaCostPercentage=0;flag96 mask;unsigned attrs=0;bool HasAttribute(unsigned v)const{return attrs&v;}bool IsAffected(uint32 fam,flag96 flags)const{return (!fam||fam==family)&&(!flags.any()||flags.overlaps(mask));}};
struct Player{bool area=true;std::map<uint32,std::vector<uint32>> origins;std::map<uint32,uint32> cooldown;int changes=0,resets=0;Player* ToPlayer(){return this;}Player const* ToPlayer()const{return this;}bool isHonorOrXPTarget(Player*){return true;}bool IsValidAttackTarget(Player*){return true;}float GetExactDist(Player*){return 30;}std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto i=origins.find(id);return i==origins.end()?std::vector<uint32>{}:i->second;}bool MatchesSpellInteraction(uint32 a,uint32 b)const{return a==b;}uint32 GetSpellCooldownDelay(uint32 id){return cooldown[id];}void ModifySpellCooldown(uint32 id,int32 delta){cooldown[id]+=delta;++changes;}};
using Unit=Player;
namespace AscensionFreePick{bool enabled=false;bool Enabled(){return enabled;}bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool DefiasPistolProcEligible(Player const*,uint32){return false;}}
struct DamageInfo{uint32 GetDamage()const{return 100;}uint32 GetAttackType()const{return 0;}uint32 GetSchoolMask()const{return 8;}uint32 GetDamageType()const{return 1;}};
struct SpellProcEntry{uint32 ProcFlags=0,AttributesMask=0,SchoolMask=0,SpellFamilyName=0;flag96 SpellFamilyMask;uint32 SpellTypeMask=0,SpellPhaseMask=1,HitMask=0,DisableEffectsMask=0,Chance=100,Charges=0;};
struct Spell{bool triggered=false;void* m_CastItem=nullptr;SpellInfo* info=nullptr;SpellInfo const* origin=nullptr;bool IsTriggered()const{return triggered;}SpellInfo const* GetSpellInfo()const{return info;}SpellInfo const* GetTriggeredByAuraSpellInfo()const{return origin;}};
struct ProcEventInfo{Player* actor;SpellInfo* spell;uint32 type=65536,school=64,spelltype=1,phase=1,hit=1;DamageInfo damage;Spell* cast=nullptr;Spell const* GetProcSpell(){return cast;}Player* GetActor(){return actor;}Player* GetActionTarget(){return actor;}DamageInfo const* GetDamageInfo(){return &damage;}SpellInfo const* GetSpellInfo(){return spell;}uint32 GetTypeMask(){return type;}uint32 GetSchoolMask(){return school;}uint32 GetSpellTypeMask(){return spelltype;}uint32 GetSpellPhaseMask(){return phase;}uint32 GetHitMask(){return hit;}};
constexpr unsigned PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS=16,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS=256,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_POS=1024,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG=4096,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS=16384,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG=65536;
constexpr unsigned SPELLFAMILY_DRUID=7,PROC_SPELL_TYPE_DAMAGE=1,PROC_SPELL_TYPE_HEAL=2,PROC_SPELL_PHASE_HIT=2;
struct SpellMgr{std::map<uint32,SpellInfo> spells;std::map<uint32,uint32> next;SpellProcEntry baseline;SpellProcEntry const* GetSpellProcEntry(uint32 spellId,bool allowPlayerScopedOverrides=true)const{
@LOOKUP@
return spellId==16880||spellId==61345||spellId==61346?&baseline:nullptr;}SpellInfo const* GetSpellInfo(uint32 id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id==2||id==3?1:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}SpellProcEntry const* GetSpellProcEntryForActor(uint32,Player const*)const;bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;};

SpellMgr mgr;SpellMgr* sSpellMgr=&mgr;
void ResetAscensionCooldown(Player*p,uint32 id,bool){p->cooldown[id]=0;++p->resets;}
@ACTORLOOKUP@
@PROC@


int main(){Player player;SpellInfo druid{2912,7,1,0,{4,0,0}},otherDruid{900003,7,1,0,{0,0,0}},mage{133,3,1,0,{1,0,0}},replacement{900001,3,1,0,{0,0,0}};mgr.spells[2912]=druid;mgr.baseline.ProcFlags=87376;mgr.baseline.SpellFamilyName=7;mgr.baseline.SpellFamilyMask={103,58720258,0};mgr.baseline.SchoolMask=72;mgr.baseline.SpellPhaseMask=3;mgr.baseline.HitMask=2;mgr.baseline.Charges=0;
for(unsigned id:{16880u,61345u,61346u}){mgr.spells[id]={id};mgr.baseline.Chance=id==16880?33:id==61345?66:100;AscensionFreePick::enabled=false;assert(mgr.GetSpellProcEntry(id)==&mgr.baseline);AscensionFreePick::enabled=true;player.area=false;assert(mgr.GetSpellProcEntryForActor(id,&player)==&mgr.baseline);player.area=true;auto proc=mgr.GetSpellProcEntryForActor(id,&player);ProcEventInfo event{&player,&druid};event.hit=2;event.phase=1;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));assert(proc->Chance==(id==16880?33:id==61345?66:100)&&proc->Charges==0&&proc->DisableEffectsMask==0);
event.phase=2;for(unsigned type:{16u,256u,1024u,4096u,16384u,65536u})for(unsigned outcome:{1u,2u}){event.type=type;event.spelltype=outcome;assert(mgr.CanSpellTriggerProcOnEvent(*proc,event));}event.spelltype=4;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));event.spelltype=1;event.hit=1;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));event.hit=2;event.spell=&otherDruid;assert(mgr.CanSpellTriggerProcOnEvent(*proc,event));event.spell=&mage;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));event.spell=&replacement;player.origins[900001]={2912};assert(mgr.CanSpellTriggerProcOnEvent(*proc,event));player.origins.clear();assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));event.spell=&druid;event.type=262144;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));}
}
