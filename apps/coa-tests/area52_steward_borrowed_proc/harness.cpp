namespace Area52Shadowseer{template<class... Args>bool InnerFocusBlocks(Args...){return false;}}
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using int64=int64_t;
struct flag96{std::array<uint32,3> v;flag96(uint32 a=0,uint32 b=0,uint32 c=0):v{a,b,c}{}bool any()const{return v[0]||v[1]||v[2];}bool overlaps(flag96 b)const{return (v[0]&b.v[0])||(v[1]&b.v[1])||(v[2]&b.v[2]);}};
constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4,BASE_ATTACK=0,SPELLFAMILY_PALADIN=10,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0,PROC_ATTR_REQ_EXP_OR_HONOR=1,PROC_ATTR_REQ_MANA_COST=2,PROC_FLAG_KILLED=1,PROC_FLAG_KILL=2,PROC_FLAG_DEATH=1u<<20,SPELL_PROC_FLAG_MASK=0x15510,PERIODIC_PROC_FLAG_MASK=262144,REQ_SPELL_PHASE_PROC_FLAG_MASK=0x15510,TAKEN_HIT_PROC_FLAG_MASK=131072,DONE_HIT_PROC_FLAG_MASK=0x15510,PROC_SPELL_PHASE_CAST=1,PROC_HIT_NORMAL=1,PROC_HIT_CRITICAL=2,PROC_HIT_ABSORB=1024;
struct SpellInfo{uint32 Id=0,family=7,ManaCost=1,ManaCostPercentage=0;flag96 mask;bool IsAffected(uint32 fam,flag96 flags)const{return (!fam||fam==family)&&(!flags.any()||flags.overlaps(mask));}};
struct Player{bool area=true;std::map<uint32,std::vector<uint32>> origins;std::map<uint32,uint32> cooldown;int changes=0,resets=0;Player* ToPlayer(){return this;}Player const* ToPlayer()const{return this;}bool isHonorOrXPTarget(Player*){return true;}bool IsValidAttackTarget(Player*){return true;}float GetExactDist(Player*){return 30;}std::vector<uint32> GetSpellInteractionOrigins(uint32 id)const{auto i=origins.find(id);return i==origins.end()?std::vector<uint32>{}:i->second;}bool MatchesSpellInteraction(uint32 a,uint32 b)const{return a==b;}uint32 GetSpellCooldownDelay(uint32 id){return cooldown[id];}void ModifySpellCooldown(uint32 id,int32 delta){cooldown[id]+=delta;++changes;}};
using Unit=Player;
namespace AscensionFreePick{bool Enabled(){return true;}bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool DefiasPistolProcEligible(Player const*,uint32){return false;}}
struct DamageInfo{uint32 GetDamage()const{return 100;}uint32 GetAttackType()const{return 0;}uint32 GetSchoolMask()const{return 8;}uint32 GetDamageType()const{return 1;}};
struct SpellProcEntry{uint32 ProcFlags=65536,AttributesMask=0,SchoolMask=0,SpellFamilyName=7;flag96 SpellFamilyMask;uint32 SpellTypeMask=1,SpellPhaseMask=1,HitMask=0;};
constexpr unsigned SPELL_SCHOOL_MASK_HOLY=2;
struct HealInfo{unsigned GetHeal()const{return 0;}};
struct ProcEventInfo{void const*GetProcSpell()const{return nullptr;}HealInfo const*GetHealInfo()const{return nullptr;}Player* actor;SpellInfo* spell;uint32 type=65536,school=64,spelltype=1,phase=1,hit=1;DamageInfo damage;Player* GetActor(){return actor;}Player* GetActionTarget(){return actor;}DamageInfo const* GetDamageInfo(){return &damage;}SpellInfo const* GetSpellInfo(){return spell;}uint32 GetTypeMask(){return type;}uint32 GetSchoolMask(){return school;}uint32 GetSpellTypeMask(){return spelltype;}uint32 GetSpellPhaseMask(){return phase;}uint32 GetHitMask(){return hit;}};
struct SpellMgr{std::map<uint32,SpellInfo> spells;std::map<uint32,uint32> next;SpellProcEntry const* GetSpellProcEntry(uint32)const{return nullptr;}SpellInfo const* GetSpellInfo(uint32 id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id==2||id==3?1:id;}uint32 GetNextSpellInChain(uint32 id){return next[id];}bool CanSpellTriggerProcOnEvent(SpellProcEntry const&,ProcEventInfo&)const;};
SpellMgr mgr;SpellMgr* sSpellMgr=&mgr;
void ResetAscensionCooldown(Player*p,uint32 id,bool){p->cooldown[id]=0;++p->resets;}
@PROC@



#include <string_view>
constexpr unsigned SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK=65,SPELLFAMILY_PRIEST=6,LOCALE_enUS=0;
struct ConsumeSpell{unsigned time=1500;unsigned GetCastTime(){return time;}};
struct ConsumeInfo{unsigned SpellFamilyName=6;char const*SpellName[1]={"Borrowed Time"};};
struct ConsumePlayer{bool exception=false;bool HasAura(unsigned id){assert(id==270532);return exception;}};
struct ConsumeApplication{ConsumePlayer player;ConsumePlayer*GetTarget(){return &player;}};
struct ConsumeEvent{ConsumeSpell*spell=nullptr;ConsumeSpell*GetProcSpell(){return spell;}};
struct ConsumeEffect{ConsumeInfo info;ConsumeInfo*GetSpellInfo(){return &info;}bool Check(ConsumeApplication*aurApp,ConsumeEvent&eventInfo){switch(65){@CONSUME@}return true;}};
int main(){Player player;SpellInfo shield{17,6,1,0,{1,0,0}},unrelated{139,6,1,0,{64,0,0}},replacement{900001,3,1,0,{0,0,0}};mgr.spells[17]=shield;ProcEventInfo event{&player,&shield};event.type=16384;event.phase=2;event.spelltype=4;
for(unsigned rank=0;rank<5;++rank){SpellProcEntry parent;parent.ProcFlags=16384;parent.SpellFamilyName=6;parent.SpellFamilyMask={1,0,0};parent.SpellTypeMask=0;parent.SpellPhaseMask=2;assert(mgr.CanSpellTriggerProcOnEvent(parent,event));event.phase=1;assert(!mgr.CanSpellTriggerProcOnEvent(parent,event));event.phase=2;event.spell=&unrelated;assert(!mgr.CanSpellTriggerProcOnEvent(parent,event));event.spell=&replacement;player.origins[900001]={17};assert(mgr.CanSpellTriggerProcOnEvent(parent,event));player.origins.clear();assert(!mgr.CanSpellTriggerProcOnEvent(parent,event));event.spell=&shield;
SpellProcEntry child;child.ProcFlags=81920;child.SpellFamilyName=0;child.SpellTypeMask=0;child.SpellPhaseMask=1;event.phase=1;for(unsigned flag:{16384u,65536u}){event.type=flag;assert(mgr.CanSpellTriggerProcOnEvent(child,event));}event.phase=2;assert(!mgr.CanSpellTriggerProcOnEvent(child,event));event.type=16384;
ConsumeEffect effect;ConsumeApplication app;ConsumeEvent consume;assert(!effect.Check(&app,consume));ConsumeSpell cast;consume.spell=&cast;assert(effect.Check(&app,consume));cast.time=0;assert(!effect.Check(&app,consume));cast.time=1500;app.player.exception=true;assert(!effect.Check(&app,consume));effect.info.SpellFamilyName=3;assert(effect.Check(&app,consume));effect.info.SpellFamilyName=6;effect.info.SpellName[0]="Other";assert(effect.Check(&app,consume));}
}
