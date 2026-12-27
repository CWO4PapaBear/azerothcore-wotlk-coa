#include <array>
#include <cassert>
#include <cstdint>
using uint32=uint32_t;using int32=int32_t;using uint8=uint8_t;using uint64=uint64_t;using SpellEffIndex=int;using TriggerCastFlags=unsigned;
@ENUMS@
constexpr unsigned MAX_SPELL_EFFECTS=3,SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,SPELL_EFFECT_TRIGGER_SPELL_WITH_VALUE=142,TRIGGERED_FULL_MASK=65535,TRIGGERED_NO_PERIODIC_RESET=1,SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT=0,SPELLVALUE_BASE_POINT0=1,SPELLVALUE_BASE_POINT1=2,SPELLVALUE_BASE_POINT2=3;
#define LOG_DEBUG(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
#define ASSERT(x) assert(x)
struct SpellImplicitTargetInfo{struct Row{int object,reference,selection,check,direction;};static std::array<Row,160> t;unsigned id=0;unsigned GetTarget()const{return id;}int GetReferenceType()const{return t[id].reference;}int GetObjectType()const{return t[id].object;}int GetCheckType()const{return t[id].check;}unsigned GetExplicitTargetMask(bool&,bool&)const;};
std::array<SpellImplicitTargetInfo::Row,160> SpellImplicitTargetInfo::t{};
struct SpellInfo{unsigned Id=0,CategoryRecoveryTime=0;struct Effect{unsigned Effect=0,TriggerSpell=0;SpellImplicitTargetInfo TargetA,TargetB;bool IsEffect()const{return Effect!=0;}unsigned GetProvidedTargetMask()const{return TargetA.GetObjectType()==TARGET_OBJECT_TYPE_UNIT?TARGET_FLAG_UNIT:0;}}Effects[3];unsigned GetExplicitTargetMask()const{unsigned mask=0;bool src=false,dst=false;for(auto&e:Effects)if(e.IsEffect()){mask|=e.TargetA.GetExplicitTargetMask(src,dst);mask|=e.TargetB.GetExplicitTargetMask(src,dst);}return mask;}bool NeedsExplicitUnitTarget()const;bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;bool IsChanneled()const{return false;}unsigned GetCategory()const{return 0;}};
struct Unit;struct TargetContainer{Unit*unit=nullptr;Unit*GetUnitTarget(){return unit;}void SetUnitTarget(Unit*p){unit=p;}void SetDst(TargetContainer const&){}};using SpellCastTargets=TargetContainer;
struct CustomSpellValues{void AddSpellMod(int,int){}};
struct Unit{bool player=false;int casts=0;Unit*recipient=nullptr;unsigned source=0;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}void RemoveSpellCooldown(unsigned){}void CastSpell(TargetContainer const&t,SpellInfo const*i,CustomSpellValues*,unsigned flags,void*,void*,unsigned original){assert(i->Id==35779&&flags==65534);++casts;recipient=t.unit;source=original;}unsigned GetFaction(){return 35;}unsigned GetLevel(){return 80;}};using Player=Unit;
struct Manager{SpellInfo warp;bool found=true;SpellInfo const*GetSpellInfo(unsigned id){return id==35779&&found?&warp:nullptr;}}manager;auto*sSpellMgr=&manager;
namespace Area52ArcaneBlast{constexpr unsigned SnapshotKey=1;}
struct Spell{Unit*m_caster;SpellInfo*m_spellInfo;Unit*unitTarget;TargetContainer m_targets;unsigned m_originalCasterGUID=42;int effectHandleMode=0,damage=0;uint64 GetScriptValue(unsigned){return 0;}void TriggerNormal(int);};
@TEMPENUM@
enum class DeathState{Alive,Corpse,Dead};
struct Creature{unsigned updates=0;void Update(unsigned){++updates;}};
struct TempSummon:Creature{Unit*owner=nullptr;uint32 m_timer=0,m_lifetime=0;TempSummonType m_type=TEMPSUMMON_MANUAL_DESPAWN;DeathState m_deathState=DeathState::Alive;bool combat=false,despawn=false,m_ControlledByPlayer=false,m_CreatedByPlayer=false;std::array<unsigned,1>m_spells{};Unit*GetSummonerUnit(){return owner;}bool IsPet(){return false;}bool IsTrigger(){return false;}bool IsInCombat(){return combat;}bool IsAlive(){return m_deathState==DeathState::Alive;}unsigned GetEntry(){return 19668;}void SetFaction(unsigned){}void SetLevel(unsigned){}void UnSummon(){despawn=true;}void Update(unsigned);void InitStats(unsigned);};
struct Hooks{void OnPlayerBeforeTempSummonInitStats(Player*,TempSummon*,unsigned&){}}hooks;auto*sScriptMgr=&hooks;
@NATIVE@
int main(){auto&t=SpellImplicitTargetInfo::t;
@ROWS@
Unit pet,enemy;SpellInfo root;root.Id=63619;root.Effects[0].Effect=64;root.Effects[0].TriggerSpell=35779;root.Effects[0].TargetA.id=6;root.Effects[1].Effect=6;root.Effects[1].TargetA.id=1;auto&warp=manager.warp;warp.Id=35779;warp.Effects[0].Effect=5;warp.Effects[0].TargetA.id=1;warp.Effects[0].TargetB.id=65;
assert(root.GetExplicitTargetMask()==TARGET_FLAG_UNIT_ENEMY&&warp.GetExplicitTargetMask()==TARGET_FLAG_UNIT);assert(warp.NeedsToBeTriggeredByCaster(&root,0));Spell s{&pet,&root,&enemy,{&enemy}};s.TriggerNormal(0);assert(!pet.casts);s.effectHandleMode=1;s.TriggerNormal(0);assert(pet.casts==1&&pet.recipient==&enemy&&pet.source==42);manager.found=false;s.TriggerNormal(0);assert(pet.casts==1);manager.found=true;
for(bool combat:{false,true})for(unsigned step:{1u,5000u,14999u,15000u,20000u}){TempSummon f;Unit owner;owner.player=true;f.owner=&owner;f.combat=combat;f.InitStats(15000);assert(f.m_timer==15000&&f.m_lifetime==15000&&f.m_type==TEMPSUMMON_TIMED_DESPAWN&&f.m_CreatedByPlayer);f.Update(step);assert(f.despawn==(step>=15000));if(step<15000){assert(f.m_timer==15000-step);f.Update(15000-step);assert(f.despawn);}}
TempSummon dead;dead.InitStats(15000);dead.m_deathState=DeathState::Dead;dead.Update(0);assert(dead.despawn);TempSummon manual;manual.InitStats(0);assert(manual.m_type==TEMPSUMMON_DEAD_DESPAWN);manual.Update(20000);assert(!manual.despawn);
}
