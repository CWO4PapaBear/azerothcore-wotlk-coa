
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <string>
#include "Area52HopliteSupportRules.h"
using uint8=std::uint8_t;
using uint32=std::uint32_t;
using int32=std::int32_t;
using int64=std::int64_t;
enum Powers {POWER_ALL=-1,POWER_MANA=0,POWER_RAGE=1};
constexpr uint32 PROC_FLAG_DONE_PERIODIC=1,PROC_FLAG_TAKEN_PERIODIC=2;
constexpr int SPELL_DAMAGE_CLASS_MELEE=2,SPELLVALUE_BASE_POINT0=0;
struct Guid {std::string ToString()const{return "fixture";}};
struct flag96 {uint32 a,b,c;flag96(uint32 x=0,uint32 y=0,uint32 z=0):a(x),b(y),c(z){}};
struct Effect {uint32 TriggerSpell=812288;int EffectIndex=0,Effect=0,ApplyAuraName=0,MiscValue=0,BasePoints=0;flag96 SpellClassMask;};
struct FixtureDuration {uint32 ID=0;int32_t Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
struct SpellInfo {
    uint32 SpellFamilyName=0;FixtureDuration const* DurationEntry=nullptr;uint32 AttributesEx3=0,AttributesEx4=0;uint32 Id=100;int DmgClass=2;std::array<Effect,3> Effects;SpellInfo const* GetFirstRankSpell()const{return this;}float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
constexpr int EFFECT_0=0,EFFECT_1=1,SPELL_AURA_NONE=0,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4,SPELLMOD_RANGE=5;
constexpr uint32 SPELL_ATTR3_SUPPRESS_CASTER_PROCS=1,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=2;
bool Area52WindMetadataEnabled=false;
@METADATA@
struct AuraEffect;
struct SpellPeriodicAuraLogInfo {SpellPeriodicAuraLogInfo(AuraEffect const*,uint32,int,int,int,float,bool){}};
struct Threat {float assist=0;void ForwardThreatForAssistingMe(void*,float value,SpellInfo const*,bool){assist+=value;}};
struct Unit {
    bool player=false,alive=true,immune=false,realm=true;
    int32 power=0,maximum=1000;int logs=0;uint32 cast=0;Unit* castTarget=nullptr;AuraEffect const* source=nullptr;Threat threat;
    Unit* ToPlayer(){return player?this:nullptr;}
    bool IsPlayer()const{return player;}
    bool IsAlive()const{return alive;}
    bool HealthBelowPct(int)const{return false;}
    bool IsValidAttackTarget(Unit*)const{return true;}
    bool HasAura(uint32)const{return false;}
    Powers getPowerType()const{return POWER_RAGE;}
    int32 GetPower(Powers)const{return power;}
    int32 GetMaxPower(Powers)const{return maximum;}
    bool IsImmunedToAuraPeriodicTick(Unit*,SpellInfo const*)const{return immune;}
    bool GainsManaWithoutThreat()const{return false;}
    Guid GetGUID()const{return {};}
    void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*){++logs;}
    int32 ModifyPower(Powers,int32 amount){int32 before=power;power=std::clamp(power+amount,0,maximum);return power-before;}
    Threat& GetThreatMgr(){return threat;}
    void CastSpell(Unit* target,uint32 id,bool,void*,AuraEffect const* effect){cast=id;castTarget=target;source=effect;}
    void CastCustomSpell(uint32,int,int,Unit*,bool,void*,AuraEffect const*){assert(false);}
};
using Player=Unit;
namespace AscensionFreePick {bool Applies(Unit* unit){return unit && unit->realm;}}
struct Scripts {bool allow=true;bool OnPlayerCanRegenerate(Player*,int32){return allow;}}scripts,*sScriptMgr=&scripts;
#define LOG_DEBUG(...) ((void)0)
struct Base {bool IsPermanent()const{return true;}};
struct AuraEffect {
    uint32 id=0;int32 m_amount=0;mutable int immuneTicks=0;SpellInfo info;Base base;
    uint32 GetId()const{return id;}
    int GetMiscValue()const{return POWER_RAGE;}
    int GetEffIndex()const{return 2;}
    SpellInfo const* GetSpellInfo()const{return &info;}
    Base const* GetBase()const{return &base;}
    Guid GetCasterGUID()const{return {};}
    void SendTickImmune(Unit*,Unit*)const{++immuneTicks;}
    void HandleObsModPowerAuraTick(Unit*,Unit*)const;
};
struct Damage {uint32 value=0;uint32 GetDamage()const{return value;}};
struct ProcEventInfo {
    Unit* actor=nullptr;Unit* target=nullptr;SpellInfo const* spell=nullptr;Damage* damage=nullptr;uint32 flags=0;
    Unit* GetActor()const{return actor;}Unit* GetActionTarget()const{return target;}
    SpellInfo const* GetSpellInfo()const{return spell;}Damage* GetDamageInfo()const{return damage;}uint32 GetTypeMask()const{return flags;}
};
struct NativeBase {virtual bool Load()=0;};
struct NativeProc : NativeBase {
    Unit* owner=nullptr;uint32 id=812297;bool prevented=false;
    Unit* GetUnitOwner(){return owner;}Unit* GetTarget(){return owner;}uint32 GetId(){return id;}
    void PreventDefaultAction(){prevented=true;}
@METHODS@
};
@TICK@
int main()
{
@CASES@
    FixtureDuration original{35,4000};SpellInfo helper;helper.Id=812288;helper.DurationEntry=&original;ConfigureArea52WindTalents(&helper);assert(helper.DurationEntry==&original);Area52WindMetadataEnabled=true;ConfigureArea52WindTalents(&helper);assert(helper.DurationEntry->Duration==3000);helper.Id=812289;helper.DurationEntry=&original;ConfigureArea52WindTalents(&helper);assert(helper.DurationEntry==&original);
    Unit owner,enemy,other;owner.player=true;NativeProc proc;proc.owner=&owner;assert(proc.Load());owner.realm=false;assert(!proc.Load());owner.realm=true;
    SpellInfo charge;ProcEventInfo event;event.actor=&owner;event.target=&enemy;event.spell=&charge;assert(proc.Check(event));
    AuraEffect effect;proc.Handle(&effect,event);assert(proc.prevented && owner.cast==812288 && owner.castTarget==&owner && owner.source==&effect);
    event.actor=&other;assert(!proc.Check(event));event.actor=&owner;event.spell=nullptr;assert(!proc.Check(event));event.spell=&charge;
    charge.Id=403;assert(!proc.Check(event));charge.Id=100;event.target=nullptr;assert(proc.Check(event));
}
