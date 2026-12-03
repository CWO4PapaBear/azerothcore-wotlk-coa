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
struct SpellProcEntry{uint32 ProcFlags=0,AttributesMask=0,SchoolMask=0,SpellFamilyName=0;flag96 SpellFamilyMask;uint32 SpellTypeMask=0,SpellPhaseMask=1,HitMask=0,DisableEffectsMask=0,Chance=100,Charges=1;};
struct Spell{bool triggered=false;void* m_CastItem=nullptr;SpellInfo* info=nullptr;SpellInfo const* origin=nullptr;bool IsTriggered()const{return triggered;}SpellInfo const* GetSpellInfo()const{return info;}SpellInfo const* GetTriggeredByAuraSpellInfo()const{return origin;}};
struct ProcEventInfo{Player* actor;SpellInfo* spell;uint32 type=65536,school=64,spelltype=1,phase=1,hit=1;DamageInfo damage;Spell* cast=nullptr;Spell const* GetProcSpell(){return cast;}Player* GetActor(){return actor;}Player* GetActionTarget(){return actor;}DamageInfo const* GetDamageInfo(){return &damage;}SpellInfo const* GetSpellInfo(){return spell;}uint32 GetTypeMask(){return type;}uint32 GetSchoolMask(){return school;}uint32 GetSpellTypeMask(){return spelltype;}uint32 GetSpellPhaseMask(){return phase;}uint32 GetHitMask(){return hit;}};
constexpr unsigned PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS=16,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS=256,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_POS=1024,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG=4096,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_POS=16384,PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG=65536;
struct SpellMgr{std::map<uint32,SpellInfo> spells;std::map<uint32,uint32> next;SpellProcEntry baseline;SpellProcEntry const* GetSpellProcEntry(uint32 spellId,bool allowPlayerScopedOverrides=true)const{
@LOOKUP@
return spellId==57529||spellId==57531?&baseline:nullptr;}SpellInfo const* GetSpellInfo(uint32 id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id==2||id==3?1:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}SpellProcEntry const* GetSpellProcEntryForActor(uint32,Player const*)const;bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;};

SpellMgr mgr;SpellMgr* sSpellMgr=&mgr;
void ResetAscensionCooldown(Player*p,uint32 id,bool){p->cooldown[id]=0;++p->resets;}
@ACTORLOOKUP@
@PROC@


using TimePoint=unsigned;struct AuraApplication{};
#define ASSERT(x) assert(x)
struct Aura{Player actor;Player* GetCaster(){return &actor;}unsigned id=57529,m_procCharges=1,updates=0;bool removed=false,prepare=true;SpellInfo info;SpellInfo const* m_spellInfo=&info;unsigned GetId(){return id;}bool IsUsingCharges(){return true;}unsigned GetCharges(){return m_procCharges;}void Remove(){removed=true;}void ModStackAmount(int){}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return prepare;}void SetNeedClientUpdateForTargets(){++updates;}void AddProcCooldown(SpellProcEntry const*,TimePoint){}SpellInfo const* GetSpellInfo(){return &info;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void ConsumeProcCharges(SpellProcEntry const*);bool TriggerAllowed(SpellProcEntry const* procEntry,ProcEventInfo& eventInfo){@TRIGGER@ return true;}};
@PREPARE@
@CONSUME@
int main(){Player player;SpellInfo eventSpell{1459,3,0,0,{0,0,0}};ProcEventInfo event{&player,&eventSpell};mgr.baseline.ProcFlags=69904;mgr.baseline.AttributesMask=8;mgr.baseline.SpellFamilyName=3;mgr.baseline.SpellFamilyMask={1631588405,4096,0};
for(unsigned id:{57529u,57531u}){mgr.spells[id]={id};AscensionFreePick::enabled=false;assert(mgr.GetSpellProcEntry(id)==&mgr.baseline);AscensionFreePick::enabled=true;assert(mgr.GetSpellProcEntry(id,false)==&mgr.baseline);player.area=false;assert(mgr.GetSpellProcEntryForActor(id,&player)==&mgr.baseline);assert(mgr.GetSpellProcEntryForActor(id,nullptr)==&mgr.baseline);player.area=true;auto proc=mgr.GetSpellProcEntry(id);assert(proc->AttributesMask==0&&proc->Charges==1&&proc->Chance==100);
for(unsigned family:{3u,6u,7u,0u})for(unsigned type:{16u,256u,1024u,4096u,16384u,65536u})for(unsigned spelltype:{1u,2u,4u}){eventSpell.family=family;event.type=type;event.spelltype=spelltype;event.phase=1;assert(mgr.CanSpellTriggerProcOnEvent(*proc,event));event.phase=2;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));event.phase=4;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));}
event.phase=1;for(unsigned type:{4u,64u,262144u,131072u}){event.type=type;assert(!mgr.CanSpellTriggerProcOnEvent(*proc,event));}
Aura aura;aura.id=id;Spell cast;cast.info=&eventSpell;event.cast=&cast;event.type=65536;assert(aura.TriggerAllowed(proc,event));cast.triggered=true;assert(!aura.TriggerAllowed(proc,event));cast.triggered=false;cast.origin=aura.m_spellInfo;assert(!aura.TriggerAllowed(proc,event));cast.origin=nullptr;
AuraApplication app;aura.PrepareProcToTrigger(&app,event,0);assert(aura.m_procCharges==0&&aura.updates==1&&!aura.removed);aura.ConsumeProcCharges(proc);assert(aura.removed);
Aura fresh;fresh.id=id;fresh.prepare=false;fresh.PrepareProcToTrigger(&app,event,0);fresh.ConsumeProcCharges(proc);assert(fresh.m_procCharges==1&&!fresh.removed);fresh.prepare=true;eventSpell.attrs=SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES;fresh.PrepareProcToTrigger(&app,event,0);fresh.ConsumeProcCharges(proc);assert(fresh.m_procCharges==1&&!fresh.removed);eventSpell.attrs=0;
AscensionFreePick::enabled=false;assert(mgr.GetSpellProcEntry(id)==&mgr.baseline);}
}
