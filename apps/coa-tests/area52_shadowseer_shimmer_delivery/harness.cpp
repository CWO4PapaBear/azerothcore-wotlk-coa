
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
using uint32=unsigned;using int32=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,MIN_GCD=1000,MAX_GCD=1500,CHEAT_COOLDOWN=1,SPELLMOD_GLOBAL_COOLDOWN=0,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_ATTR0_USES_RANGED_SLOT=1,SPELL_ATTR0_IS_ABILITY=2,UNIT_MOD_CAST_SPEED=0;
struct SpellInfo{unsigned Id=760216,StartRecoveryCategory=0;int StartRecoveryTime=0,RecoveryTime=40000,CategoryRecoveryTime=8000,DmgClass=1;bool HasAttribute(int)const{return false;}};
unsigned now=0;namespace GameTime{struct Time{unsigned count(){return now;}};Time GetGameTimeMS(){return {};}}unsigned getMSTimeDiff(unsigned a,unsigned b){return b-a;}
struct GlobalCooldown{unsigned duration,cast_time,generation;GlobalCooldown(unsigned a=0,unsigned b=0,unsigned c=0):duration(a),cast_time(b),generation(c){}};
struct GlobalCooldownMgr{using GlobalCooldownList=std::map<unsigned,GlobalCooldown>;GlobalCooldownList m_GlobalCooldowns;unsigned m_lastGeneration=0;bool HasGlobalCooldown(SpellInfo const*)const;unsigned GetGlobalCooldown(SpellInfo const*)const;unsigned AddGlobalCooldown(SpellInfo const*,unsigned);};
struct Charm{GlobalCooldownMgr mgr;GlobalCooldownMgr&GetGlobalCooldownMgr(){return mgr;}};
struct Unit{bool player=true,flight=false;int teleports=0;float x=0,y=0,z=0,o=0;Charm*charm=nullptr;GlobalCooldownMgr mgr;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}Charm*GetCharmInfo(){return charm;}bool GetCommandStatus(int){return false;}void ApplySpellMod(unsigned,int,int&,void*){}float GetFloatValue(int){return 1;}bool HasActiveSpell(unsigned){return false;}bool HasAura(unsigned){return false;}bool MatchesSpellInteraction(unsigned a,unsigned b){return a==b;}GlobalCooldownMgr&GetGlobalCooldownMgr(){return mgr;}bool IsInFlight(){return flight;}void NearTeleportTo(float a,float b,float c,float d,bool){x=a;y=b;z=c;o=d;++teleports;}};using Player=Unit;
namespace AscensionMysticEnchant{int DefiasGlobalCooldownDelta(Unit*,unsigned){return 0;}}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->player;}int ApplyAgileStrikes(Unit*,SpellInfo const*,int v){return v;}}
namespace AscensionGlobalCooldown{bool IsUsableDuringGlobalCooldown(SpellInfo const*){return false;}}
struct Script{void OnSpellGlobalCooldown(void*,int&){}}script;auto*sScriptMgr=&script;
struct Position{float x=20,y=1,z=2,o=3;float GetPositionX(){return x;}float GetPositionY(){return y;}float GetPositionZ(){return z;}float GetOrientation(){return o;}Position GetPosition(){return *this;}};
struct Targets{bool dst=true;bool HasDst(){return dst;}};
struct Spell{Unit*m_caster;SpellInfo const*m_spellInfo;Unit*unitTarget;Position*destTarget;Targets m_targets;int effectHandleMode=1;unsigned m_globalCooldownGeneration=0;void EffectLeap(int);void TriggerGlobalCooldown();bool HasGlobalCooldown()const;};
@NATIVE@
int main()
{
 Unit caster;SpellInfo info;Position position;Spell spell{&caster,&info,&caster,&position,{}};spell.EffectLeap(0);assert(caster.teleports==1&&caster.x==20&&caster.y==1&&caster.z==2&&caster.o==3);
 caster.flight=true;spell.EffectLeap(0);assert(caster.teleports==1);caster.flight=false;spell.m_targets.dst=false;spell.EffectLeap(0);assert(caster.teleports==1);spell.m_targets.dst=true;spell.effectHandleMode=0;spell.EffectLeap(0);assert(caster.teleports==1);spell.effectHandleMode=1;spell.unitTarget=nullptr;spell.EffectLeap(0);assert(caster.teleports==1);
 SpellInfo ordinary;ordinary.Id=686;ordinary.StartRecoveryCategory=133;ordinary.StartRecoveryTime=1500;caster.mgr.AddGlobalCooldown(&ordinary,1500);assert(!spell.HasGlobalCooldown());spell.TriggerGlobalCooldown();assert(!spell.m_globalCooldownGeneration&&caster.mgr.GetGlobalCooldown(&ordinary)==1500&&caster.mgr.m_GlobalCooldowns.size()==1);
 Spell control{&caster,&ordinary,&caster,&position,{}};control.TriggerGlobalCooldown();assert(control.m_globalCooldownGeneration&&control.HasGlobalCooldown());now=1500;assert(!control.HasGlobalCooldown());
}
