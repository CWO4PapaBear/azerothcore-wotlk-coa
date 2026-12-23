
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <vector>
using uint32=unsigned;using uint8=unsigned char;using int32=int;using ObjectGuid=unsigned;using SpellEffIndex=int;using AuraEffectHandleModes=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_EFFECT_SCRIPT_EFFECT=77,SPELL_AURA_PERIODIC_DAMAGE=3,SPELLFAMILY_WARLOCK=5,EFFECT_0=0,MAX_SPELL_EFFECTS=3,SPELL_ATTR5_SPELL_HASTE_AFFECTS_PERIODIC=1,SPELL_ATTR2_NO_TARGET_PER_SECOND_COST=2,IN_MILLISECONDS=1000,SPELL_EFFECT_ANY=0;
struct Unit;struct Aura;struct AuraEffect;struct ProcEventInfo;
struct SpellEffectInfo{unsigned Effect=173;int MiscValue=172,MiscValueB=0;unsigned TriggerSpell=0;};struct SpellInfo{unsigned Id=47422;int ManaPerSecond=0,ManaPerSecondPerLevel=0,nativeDuration=18000;SpellEffectInfo Effects[3];int GetMaxDuration()const{return nativeDuration;}bool HasAttribute(int)const{return false;}};
struct AuraApplication{Aura*base;Unit*target=nullptr;Aura*GetBase()const{return base;}Unit*GetTarget(){return target;}};
struct Unit{using AuraApplicationMap=std::multimap<unsigned,AuraApplication*>;using AuraApplicationMapBounds=std::pair<AuraApplicationMap::const_iterator,AuraApplicationMap::const_iterator>;AuraApplicationMap m_appliedAuras;unsigned guid=1;bool area=true;float speed=.8f;Unit*ToPlayer(){return this;}unsigned GetGUID(){return guid;}bool HasDurationShorteningPeriodicHaste(SpellInfo const*){return true;}float GetPeriodicHasteMultiplier(SpellInfo const*){return speed;}AuraApplication*GetAuraApplication(unsigned,unsigned=0,unsigned=0,uint8=0,AuraApplication* =nullptr)const;AuraApplication*GetAuraApplicationOfRankedSpell(unsigned,unsigned=0,unsigned=0,uint8=0,AuraApplication* =nullptr)const;Aura*GetAuraOfRankedSpell(unsigned,unsigned=0,unsigned=0,uint8=0)const;AuraEffect*GetAuraEffect(int,int,int,int,int,unsigned);void CastSpell(Unit*,SpellInfo const*,bool,void*,AuraEffect const*);};
struct Aura{SpellInfo info;SpellInfo*m_spellInfo=&info;Unit*caster;int duration=1234,m_maxDuration=18000,m_timeCla=0;bool removed=false;unsigned owner=1;AuraEffect*m_effects[3]{};explicit Aura(Unit*u):caster(u){}Unit*GetCaster(){return caster;}int GetDuration(){return duration;}int GetMaxDuration(){return m_maxDuration;}void SetDuration(int v){duration=v;}void SetMaxDuration(int v){m_maxDuration=v;}int CalcMaxDuration(){return info.nativeDuration;}void Remove(){removed=true;}unsigned GetEffectMask()const{return 1;}unsigned GetCasterGUID()const{return owner;}unsigned GetCastItemGUID()const{return 0;}AuraEffect*GetEffect(unsigned i){return m_effects[i];}void RefreshDuration(bool=false);void RefreshTimersWithMods();};
struct AuraEffect{Aura*base;SpellInfo*traitInfo=nullptr;SpellInfo const*GetSpellInfo()const{return traitInfo;}unsigned GetEffIndex()const{return 0;}void TriggerNormal(AuraApplication*,ProcEventInfo&);int timer=777,number=3,amount=100,recalculated=0;Aura*GetBase(){return base;}bool IsPeriodic(){return true;}void ResetTicks(){number=0;}void CalculatePeriodic(Unit*,bool,bool){}Unit*GetCaster(){return base->caster;}int CalculateAmount(Unit*){++recalculated;return 123;}void ChangeAmount(int n,bool){amount=n;}};
AuraEffect*Unit::GetAuraEffect(int,int,int,int,int,unsigned owner){Aura*a=GetAuraOfRankedSpell(172,owner);return a?a->GetEffect(0):nullptr;}
struct SpellMgr{SpellInfo helper;SpellMgr(){helper.Effects[0].MiscValue=172;helper.Effects[1].MiscValue=997103;helper.Effects[2].MiscValue=300073;}SpellInfo const*GetSpellInfo(unsigned id){return id==47422?&helper:nullptr;}std::map<unsigned,unsigned>first,next;unsigned GetFirstSpellInChain(unsigned id){auto i=first.find(id);return i==first.end()?id:i->second;}unsigned GetNextSpellInChain(unsigned id){return next[id];}static unsigned GetScriptTwinOf(unsigned){return 0;}}manager;auto*sSpellMgr=&manager;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct Spell{int effectHandleMode=1,damage=1;Unit*unitTarget;Unit*m_caster;SpellInfo*m_spellInfo;void EffectAscensionRefreshAura(int);};
struct Hook{template<class T>void operator+=(T){}};struct SpellScript{Unit*caster;Unit*target;SpellInfo*info;Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return target;}SpellInfo*GetSpellInfo(){return info;}Hook OnEffectHitTarget;virtual void Register(){}};
#define PrepareSpellScript(x) public:
#define SpellEffectFn(...) 0
struct ProcEventInfo{Unit*actor;Unit*target;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}};
#define LOG_ERROR(...) ((void)0)
#define LOG_DEBUG(...) ((void)0)
@NATIVE@
void Unit::CastSpell(Unit*target,SpellInfo const*info,bool,void*,AuraEffect const*){Spell cast{1,1,target,this,const_cast<SpellInfo*>(info)};for (unsigned slot=0;slot<3;++slot)cast.EffectAscensionRefreshAura(slot);}

int main()
{
 @SETUP@
 for (unsigned root:{172u,997103u,300073u})for (int maximum:{14400,18000})
 {
  Unit caster,target;Aura own{&caster},foreign{&caster};own.m_maxDuration=maximum;foreign.m_maxDuration=maximum;foreign.owner=2;AuraEffect ownTick{&own},foreignTick{&foreign};own.m_effects[0]=&ownTick;foreign.m_effects[0]=&foreignTick;AuraApplication a{&own},b{&foreign};
  unsigned slot=root==172?0:root==997103?1:2;
  auto ranks=root==172?std::vector<unsigned>{@RANKS@}:std::vector<unsigned>{root};
  for (unsigned rank:ranks)
  {
   target.m_appliedAuras={{rank,&b},{rank,&a}};SpellInfo info;info.Effects[slot].MiscValue=root;Spell spell{1,slot==2?0:1,&target,&caster,&info};own.duration=1234;ownTick.number=3;ownTick.timer=777;spell.EffectAscensionRefreshAura(slot);assert(own.duration==maximum&&ownTick.number==0&&ownTick.timer==777&&ownTick.amount==100&&foreign.duration==1234);
   spell_warl_everlasting_affliction legacy;legacy.caster=&caster;legacy.target=&target;legacy.info=&info;legacy.HandleScriptEffect(0);assert(!ownTick.recalculated&&own.duration==maximum);
   target.m_appliedAuras={{rank,&b}};spell.EffectAscensionRefreshAura(slot);assert(foreign.duration==1234);target.m_appliedAuras={{rank,&a}};spell.effectHandleMode=0;own.duration=1;spell.EffectAscensionRefreshAura(slot);assert(own.duration==1);
  }
 }
 {
  Unit caster,target;Aura own{&caster},foreign{&caster};foreign.owner=2;AuraEffect tick{&own};own.m_effects[0]=&tick;AuraApplication a{&own},b{&foreign};target.m_appliedAuras={{47813,&b},{47813,&a}};SpellInfo parent;parent.Id=47203;parent.Effects[0].TriggerSpell=47422;Aura trait{&caster};AuraEffect proc{&trait};proc.traitInfo=&parent;AuraApplication app{&trait,&caster};ProcEventInfo event{&caster,&target};
  for (int i=0;i<3;++i){own.duration=1;proc.TriggerNormal(&app,event);assert(own.duration==18000&&foreign.duration==1234&&tick.amount==100&&tick.timer==777);}
 }

}
