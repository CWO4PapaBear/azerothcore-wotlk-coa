#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <list>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using uint64=std::uint64_t;using ObjectGuid=uint64;using AuraRemoveMode=unsigned;
@POWERS@
constexpr unsigned CHEAT_POWER=1,CLASS_SON_OF_ARUGAL=1,SPELLMOD_SPELL_COST_REFUND_ON_FAIL=1,SPELL_MISS_NONE=0,SPELL_MISS_BLOCK=1,SPELL_MISS_ABSORB=2,SPELL_MISS_REFLECT=3,UNIT_FLAG_STUNNED=1,UNIT_STAND_STATE_STAND=0,UNIT_STATE_ROOT=2,UNIT_STATE_STUNNED=4,AURA_EFFECT_HANDLE_REAL=1,SPELL_ATTR1_AURA_UNIQUE=1;
namespace AscensionBloodmage {constexpr unsigned PooledVitalityTalent=1,PooledVitality=2;}
#define LOG_ERROR(...) ((void)0)
int irand(int a,int){return a;}
namespace GameTime {auto GetGameTimeMS(){return std::chrono::milliseconds(0);}}
struct Unit;using Player=Unit;struct Spell;
namespace AscensionFreePick {bool Applies(Unit const*);}
struct Unit {bool player=true,cheat=false,alive=true,los=true,flight=false,creature=false,mounted=false,rooted=false,castStopped=false;int32 health=10000,power=10000;unsigned level=80,flags=0,state=0,suppressed=0;Unit* pet=nullptr;Unit* charm=nullptr;Unit* owner=nullptr;Unit* victim=nullptr;
 bool IsPlayer()const{return player;}Unit* ToPlayer(){return player?this:nullptr;}bool GetCommandStatus(unsigned){return cheat;}Unit* GetSpellModOwner(){return nullptr;}void ApplySpellMod(unsigned,unsigned,uint32&,Spell*){}unsigned getClass(){return 42;}bool HasAura(unsigned){return false;}void* GetAuraOfRankedSpell(unsigned){return nullptr;}unsigned GetLevel()const{return level;}unsigned GetHealth(){return health;}int32 ModifyHealth(int32 n){health+=n;return n;}unsigned GetPower(Powers){return power;}int32 ModifyPower(Powers,int32 n){power+=n;return n;}void SetLastManaUse(unsigned){}
 Unit* GetGuardianPet(){return pet;}Unit* GetCharm(){return charm;}bool IsAlive()const{return alive;}bool IsWithinLOSInMap(Unit* p){return los&&p->los;}
 bool IsInFlight(){return flight;}void SetTarget(ObjectGuid=0){}void SetUnitFlag(unsigned v){flags|=v;}void RemoveUnitFlag(unsigned v){flags&=~v;}void SetStandState(unsigned){}void SetRooted(bool v,bool){rooted=v;}void CastStop(){castStopped=true;}Unit* GetVictim(){return victim;}ObjectGuid GetGUID(){return 7;}bool IsCreature(){return creature;}Unit* GetOwner(){return owner;}Unit* GetCharmer(){return nullptr;}bool IsMounted(){return mounted;}bool HasUnitState(unsigned v){return state&v;}Unit& GetThreatMgr(){return *this;}void EvaluateSuppressed(){++suppressed;}void SetControlled(bool v,unsigned which){assert(which==UNIT_STATE_STUNNED);SetStunned(v);}void SetStunned(bool);
};
namespace AscensionFreePick {bool Applies(Unit const* p){return p&&p->player;}}
struct Info {unsigned Id=755,SpellFamilyName=5,ManaPerSecond=5,ManaPerSecondPerLevel=0,StackAmount=10;int PowerType=POWER_HEALTH;unsigned CalcMaxAuraStacks(Unit*)const{return StackAmount;}bool HasAttribute(unsigned)const{return false;}};
struct TargetInfo {ObjectGuid targetGUID=0;unsigned missCondition=0;};struct Targets {ObjectGuid GetUnitTargetGUID(){return 0;}};
struct Spell {Unit* m_caster;Info const* m_spellInfo;void* m_CastItem=nullptr;void* m_triggeredByAuraSpell=nullptr;uint32 m_powerCost=0;Targets m_targets;std::list<TargetInfo> m_UniqueTargetInfo;bool IsTriggered(){return false;}void SetScriptValue(unsigned,unsigned){}void TakeRunePower(bool){}void TakePower();};
struct Aura;namespace Area52Steward {bool PausesAlignedDuration(Aura const*){return false;}}
struct Aura {Info const* m_spellInfo;int32 m_duration=10000,m_timeCla=1000;int32 maximum=10000;unsigned m_stackAmount=1,refreshes=0;bool removed=false;Unit* caster=nullptr;Unit* GetCaster(){return caster;}unsigned GetStackAmount(){return m_stackAmount;}void Remove(AuraRemoveMode=0){removed=true;m_duration=0;}void RefreshSpellMods(){}void RefreshTimers(bool){++refreshes;m_duration=maximum;}void SetCharges(unsigned){}unsigned CalcMaxCharges(){return 0;}void SetStackAmount(unsigned n){m_stackAmount=n;}void SetNeedClientUpdateForTargets(){}void Update(uint32,Unit*);bool ModStackAmount(int32,AuraRemoveMode,bool=false);};
struct AuraApplication {Unit* owner;Unit* GetTarget()const{return owner;}};
struct AuraEffect {void HandleAuraModStun(AuraApplication const*,uint8,bool)const;};
enum SpellCastResult {SPELL_CAST_OK,SPELL_FAILED_NO_PET,SPELL_FAILED_CUSTOM_ERROR,SPELL_FAILED_LINE_OF_SIGHT};constexpr unsigned SPELL_CUSTOM_ERROR_PET_IS_DEAD=1;
struct PetLOS {Unit* caster;unsigned error=0;Unit* GetCaster(){return caster;}void SetCustomCastResultMessage(unsigned e){error=e;}@PETLOS@};
@TAKEPOWER@
@CHANNEL@
@STACK@
@STUN@
@APPLYSTUN@
int main()
{
 std::vector<std::array<unsigned,4>> cases={@CASES@};assert(cases.size()==9);
 for (auto [id,initial,perSecond,perLevel]:cases)
 {
  Info info;info.Id=id;info.ManaPerSecond=perSecond;info.ManaPerSecondPerLevel=perLevel;Unit caster;Spell spell{&caster,&info};spell.m_powerCost=initial;spell.TakePower();assert(caster.health==10000-int(initial)&&caster.power==10000);
  Aura aura{&info};aura.m_timeCla=0;for (unsigned second=1;second<=10;++second){aura.Update(1000,&caster);assert(caster.health==10000-int(initial));}auto health=caster.health;aura.Update(1000,&caster);assert(caster.health==health);
  for (unsigned exemption=0;exemption<3;++exemption){caster.health=10000;caster.cheat=exemption==0;spell.m_CastItem=exemption==1?&caster:nullptr;spell.m_triggeredByAuraSpell=exemption==2?&caster:nullptr;spell.TakePower();assert(caster.health==10000);}caster.cheat=false;spell.m_CastItem=nullptr;spell.m_triggeredByAuraSpell=nullptr;spell.m_powerCost=0;spell.TakePower();assert(caster.health==10000);
 }
 Unit caster,pet;PetLOS los{&caster};assert(los.CheckCast()==SPELL_FAILED_NO_PET);caster.pet=&pet;assert(los.CheckCast()==SPELL_CAST_OK);pet.alive=false;assert(los.CheckCast()==SPELL_FAILED_CUSTOM_ERROR&&los.error==1);pet.alive=true;pet.los=false;assert(los.CheckCast()==SPELL_FAILED_LINE_OF_SIGHT);pet.los=true;caster.pet=nullptr;caster.charm=&pet;assert(los.CheckCast()==SPELL_CAST_OK);
 for (unsigned max:{5u,10u}){Info info;info.StackAmount=max;Aura aura{&info};aura.maximum=max==5?30000:15000;aura.m_duration=1;assert(!aura.ModStackAmount(1,0));assert(aura.m_stackAmount==2&&aura.m_duration==aura.maximum&&aura.refreshes==1);aura.m_stackAmount=max;aura.m_duration=1;assert(!aura.ModStackAmount(1,0));assert(aura.m_stackAmount==max&&aura.m_duration==aura.maximum&&aura.refreshes==2);aura.m_duration=1234;assert(!aura.ModStackAmount(-1,0));assert(aura.m_duration==1234&&aura.refreshes==2);aura.m_timeCla=0;aura.Update(1234,nullptr);assert(aura.m_duration==0);assert(aura.ModStackAmount(-int(max),0)&&aura.removed);}
 for (unsigned duration:{12000u,20000u}){Info info;info.Id=duration==12000?781300:780999;info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration=int(duration);aura.maximum=int(duration);aura.Update(duration-1,nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1000,nullptr);assert(aura.m_duration==0);}
 @ALLTIMERS@
 {Info info;info.Id=854748;info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration=4000;aura.maximum=4000;aura.Update(3999,nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1,nullptr);assert(aura.m_duration==0);}
 {Info info;info.Id=811116;info.ManaPerSecond=0;Aura aura{&info};aura.m_timeCla=0;aura.m_duration=4500;aura.maximum=4500;aura.Update(4499,nullptr);assert(aura.m_duration==1);aura.Update(1,nullptr);assert(aura.m_duration==0);aura.Update(1,nullptr);assert(aura.m_duration==0);}
 Unit victim;victim.player=false;AuraApplication app{&victim};AuraEffect stun;stun.HandleAuraModStun(&app,0,true);assert(victim.flags==0);stun.HandleAuraModStun(&app,1,true);assert((victim.flags&UNIT_FLAG_STUNNED)&&victim.rooted&&victim.castStopped&&victim.suppressed==1);stun.HandleAuraModStun(&app,1,false);assert(!(victim.flags&UNIT_FLAG_STUNNED)&&!victim.rooted);victim.state=UNIT_STATE_ROOT;stun.HandleAuraModStun(&app,1,true);stun.HandleAuraModStun(&app,1,false);assert(victim.rooted);victim.flags=0;victim.flight=true;stun.HandleAuraModStun(&app,1,true);assert(victim.flags==0);
}
