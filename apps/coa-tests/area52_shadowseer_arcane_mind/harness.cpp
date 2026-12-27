#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;using int32=std::int32_t;
enum{MIN_GCD=1000,MAX_GCD=1500,CHEAT_COOLDOWN=1,SPELLMOD_GLOBAL_COOLDOWN=21,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_ATTR0_USES_RANGED_SLOT=1,SPELL_ATTR0_IS_ABILITY=2,UNIT_MOD_CAST_SPEED=0};
struct SpellInfo{uint32 Id=86397;int32 StartRecoveryTime=500,RecoveryTime=0,CategoryRecoveryTime=0;uint32 StartRecoveryCategory=133,DmgClass=1;bool HasAttribute(unsigned)const{return false;}};
struct GlobalCooldownMgr{int value=-1;unsigned AddGlobalCooldown(SpellInfo const*,int duration){value=duration;return 1;}int GetGlobalCooldown(SpellInfo const*){return 0;}};
struct Charm{GlobalCooldownMgr cooldown;GlobalCooldownMgr&GetGlobalCooldownMgr(){return cooldown;}};
struct Unit;using Player=Unit;
struct Unit{bool player=true,area=true,cheat=false,replacement=false;unsigned rank=0;float haste=1;GlobalCooldownMgr cooldown;Charm*charm=nullptr;
 bool IsPlayer(){return player;}Player*ToPlayer(){return player?this:nullptr;}bool GetCommandStatus(unsigned){return cheat;}float GetFloatValue(unsigned){return haste;}Charm*GetCharmInfo(){return charm;}GlobalCooldownMgr&GetGlobalCooldownMgr(){return cooldown;}
 bool HasAura(unsigned id){return rank==id;}bool HasActiveSpell(unsigned id){return rank==id;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacement&&id==900001&&root==86397);}
 void ApplySpellMod(unsigned id,unsigned,int&gcd,void*){if(rank==12501&&(id==86397||id==86401||id==1436397||id==1436401||(replacement&&id==900001)))gcd=0;}
};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}int ApplyAgileStrikes(Unit*,SpellInfo const*,int duration){return duration;}}
namespace AscensionMysticEnchant{int DefiasGlobalCooldownDelta(Unit*,unsigned){return 0;}}
namespace AscensionGlobalCooldown{bool IsUsableDuringGlobalCooldown(SpellInfo const*){return false;}}
struct Scripts{void OnSpellGlobalCooldown(void*,int&){}}scripts,*sScriptMgr=&scripts;
struct Spell{Unit*m_caster;SpellInfo const*m_spellInfo;unsigned m_globalCooldownGeneration=0;void TriggerGlobalCooldown();};
@FUNCTION@
int main(){Unit p;SpellInfo info;Spell spell{&p,&info};
 for(unsigned rank:{0u,11232u,12500u,12501u}){p.rank=rank;info.Id=86397;spell.TriggerGlobalCooldown();assert(p.cooldown.value==(rank==12501?0:500));}
 for(unsigned id:{86401u,1436397u,1436401u}){info.Id=id;info.StartRecoveryTime=0;p.cooldown.value=-1;spell.TriggerGlobalCooldown();assert(p.cooldown.value==-1);}info.StartRecoveryTime=500;
 p.rank=12501;info.Id=686;spell.TriggerGlobalCooldown();assert(p.cooldown.value==500);
 info.Id=900001;p.replacement=true;spell.TriggerGlobalCooldown();assert(p.cooldown.value==0);p.replacement=false;spell.TriggerGlobalCooldown();assert(p.cooldown.value==500);
 info.Id=86397;p.area=false;spell.TriggerGlobalCooldown();assert(p.cooldown.value==500);p.area=true;
 info.Id=686;info.StartRecoveryTime=1500;p.rank=0;p.haste=.1f;spell.TriggerGlobalCooldown();assert(p.cooldown.value==1000);p.haste=2;spell.TriggerGlobalCooldown();assert(p.cooldown.value==1500);p.haste=1;
 p.player=false;Charm charm;p.charm=&charm;spell.TriggerGlobalCooldown();assert(charm.cooldown.value==1500);p.player=true;p.charm=nullptr;
 p.cheat=true;p.cooldown.value=-1;spell.TriggerGlobalCooldown();assert(p.cooldown.value==-1);p.cheat=false;
 info.StartRecoveryTime=0;p.cooldown.value=-1;spell.TriggerGlobalCooldown();assert(p.cooldown.value==-1);
}
