
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <set>
#include <vector>
using uint32=unsigned;using uint8=unsigned char;using int32=int;using uint64=unsigned long long;using SpellEffIndex=int;using AuraEffectHandleModes=int;using TriggerCastFlags=unsigned;
constexpr int MAX_SPELL_EFFECTS=3,EFFECT_0=0,EFFECT_2=2,FORM_SHADOW=28,FORM_CAT=1,TARGET_FLAG_UNIT_MASK=1,TARGET_FLAG_DEST_LOCATION=2,TARGET_CHECK_ENTRY=1,TARGET_UNIT_CASTER=1,TARGET_DEST_CASTER=18,SPELL_EFFECT_TRIGGER_SPELL_WITH_VALUE=142,SPELL_EFFECT_SCHOOL_DAMAGE=2,SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,AURA_EFFECT_HANDLE_REAL=1,VoidTouchedStack=833216,SPELL_EFFECT_HANDLE_LAUNCH=0,SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,TRIGGERED_FULL_MASK=65535,TRIGGERED_NO_PERIODIC_RESET=1,SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT=0,SPELLVALUE_BASE_POINT0=1,SPELLVALUE_BASE_POINT1=2,SPELLVALUE_BASE_POINT2=3;
#define LOG_DEBUG(...) ((void)0)
struct Unit;struct Targets{Unit*unit=nullptr;void SetUnitTarget(Unit*u){unit=u;}Unit*GetUnitTarget(){return unit;}void SetDst(Targets const&){}};
using SpellCastTargets=Targets;struct SpellInfo{unsigned Id=0,CategoryRecoveryTime=0;struct Target{unsigned GetCheckType()const{return 0;}unsigned GetTarget()const{return TARGET_UNIT_CASTER;}};struct Effect{unsigned Effect=6,TriggerSpell=0;Target TargetA,TargetB;bool IsEffect()const{return Effect!=0;}unsigned GetProvidedTargetMask()const{return 0;}int CalcValue()const{return @EXTEND@;}}Effects[3];bool NeedsExplicitUnitTarget()const;bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;unsigned GetExplicitTargetMask()const{return 0;}bool IsChanneled()const{return false;}unsigned GetCategory()const{return 0;}};
struct Aura{int duration=@DURATION@;int GetDuration()const{return duration;}void SetDuration(int n){duration=n;}};
struct CustomSpellValues{void AddSpellMod(int,int){}};
struct Unit{bool player=true,active=true,attackable=true,own=true,buffPresent=false;unsigned form=0;Aura buff;std::set<unsigned>spells,auras;unsigned added=0,removed=0,launches=0;Unit*recipient=nullptr;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}bool IsValidAttackTarget(Unit*u){return u&&u->attackable;}Aura*GetAura(unsigned id,unsigned guid){return id==760185&&guid==1&&own&&buffPresent?&buff:nullptr;}unsigned GetGUID(){return 1;}unsigned GetShapeshiftForm(){return form;}bool HasSpell(unsigned id){return spells.contains(id);}bool HasActiveSpell(unsigned id){return spells.contains(id);}bool HasAura(unsigned id){return auras.contains(id);}void AddAura(unsigned id,Unit*u){added=id;recipient=u;}void RemoveAurasDueToSpell(unsigned id){removed=id;}void RemoveSpellCooldown(unsigned){}void CastSpell(Targets const&,SpellInfo const*info,CustomSpellValues*,unsigned,void*,void*,unsigned){assert(info->Id==760185);++launches;buffPresent=true;own=true;buff.duration=@DURATION@;}};using Player=Unit;
std::vector<unsigned>pain={@PAIN@};struct Manager{SpellInfo helper,buff;Manager(){buff.Id=760185;}SpellInfo const*GetSpellInfo(unsigned id){return id==760186?&helper:id==760185?&buff:nullptr;}unsigned GetLastSpellInChain(unsigned id){assert(id==589);return pain.back();}unsigned GetPrevSpellInChain(unsigned id){auto i=std::find(pain.begin(),pain.end(),id);assert(i!=pain.end());return i==pain.begin()?0:*(i-1);}}manager;auto*sSpellMgr=&manager;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}namespace Area52ArcaneBlast{constexpr unsigned SnapshotKey=1;}
struct Hook{template<class T>void operator+=(T){}};struct SpellScript{Unit*caster=nullptr;Unit*hit=nullptr;Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return hit;}bool ValidateSpellInfo(std::initializer_list<unsigned>){return true;}virtual bool Validate(SpellInfo const*){return true;}virtual bool Load(){return true;}virtual void Register(){}Hook OnEffectHitTarget;};struct AuraScript{Unit*target=nullptr;Unit*GetTarget(){return target;}virtual void Register(){}Hook AfterEffectRemove;};struct AuraEffect{};
#define PrepareSpellScript(x) public:
#define PrepareAuraScript(x) public:
#define SpellEffectFn(...) 0
#define AuraEffectRemoveFn(...) 0
struct Spell{Unit*m_caster;SpellInfo*m_spellInfo;Unit*unitTarget=nullptr;Targets m_targets;unsigned m_originalCasterGUID=1;int effectHandleMode=0,damage=0;uint64 GetScriptValue(unsigned){return 0;}void TriggerNormal(int);};
@NATIVE@
int main()
{
 for (unsigned id:{@ROOTS@})for (unsigned hits=0;hits<=10;++hits){Unit caster,enemy;SpellInfo root;root.Id=id;root.Effects[1].TriggerSpell=760185;Spell spell{&caster,&root,&caster,{&enemy}};spell.TriggerNormal(1);assert(caster.launches==1&&caster.buffPresent);spell.effectHandleMode=1;spell.TriggerNormal(1);assert(caster.launches==1);spell_area52_void_eruption script;script.caster=&caster;script.hit=&enemy;assert(script.Validate(&root)&&script.Load());for (unsigned i=0;i<hits;++i)script.Landed(0);assert(caster.buff.duration==@DURATION@+int(hits)*@EXTEND@);}
 Unit caster,enemy;spell_area52_void_eruption script;script.caster=&caster;script.hit=&enemy;caster.buffPresent=true;caster.own=false;script.Landed(0);assert(caster.buff.duration==@DURATION@);caster.own=true;script.hit=nullptr;script.Landed(0);script.hit=&enemy;enemy.attackable=false;script.Landed(0);assert(caster.buff.duration==@DURATION@);enemy.attackable=true;
 for (unsigned active:pain){caster.spells={active};caster.form=FORM_SHADOW;caster.added=0;script.Landed(0);assert(caster.added==active&&caster.recipient==&enemy);}
 caster.spells={pain.front(),pain.back()};caster.added=0;script.Landed(0);assert(caster.added==pain.back());caster.spells.clear();caster.added=0;script.Landed(0);assert(!caster.added);
 for (unsigned aura:{275737u,982807u,1575492u}){caster.spells={pain.back(),973827};caster.form=FORM_CAT;caster.auras={aura};script.Landed(0);assert(caster.added==pain.back());caster.added=0;caster.auras.clear();script.Landed(0);assert(!caster.added);caster.auras={aura};caster.spells.erase(973827);script.Landed(0);assert(!caster.added);}
 caster.active=false;assert(!script.Load());caster.active=true;caster.player=false;assert(!script.Load());aura_hero_priest_void_eruption_buff cleanup;cleanup.target=&caster;cleanup.AfterRemove(nullptr,0);assert(caster.removed==833216);
}
