#include <algorithm>
#include <array>
#include <cassert>
#include <climits>
#include <cstdint>
#include <initializer_list>
#include <limits>
#include <list>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;
constexpr unsigned SPELL_PRIEST_VAMPIRIC_EMBRACE_HEAL=15290,SPELL_PRIEST_VAMPIRISM=277003,SPELLFAMILY_PRIEST=6,SPELL_SCHOOL_MASK_SHADOW=32,PROC_FLAG_DONE_PERIODIC=262144,MECHANIC_BLEED=15,EFFECT_0=0,SPELL_AURA_DUMMY=4,TARGET_UNIT_CASTER_AREA_PARTY=20,HEAL=3;
constexpr float VAMPIRISM_HEALING_POWER_COEFFICIENT=1500.f/3500.f;constexpr int VAMPIRISM_HEAL_CAP_PCT=5;
struct flag96{std::array<unsigned,3>v{};flag96()=default;flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}explicit operator bool()const{return v[0]||v[1]||v[2];}unsigned operator[](unsigned i)const{return v[i];}friend bool operator&(flag96 const&a,flag96 const&b){return(a.v[0]&b.v[0])||(a.v[1]&b.v[1])||(a.v[2]&b.v[2]);}};
struct Unit;using Player=Unit;using WorldObject=Unit;struct AuraEffect;
struct SpellInfo{unsigned Id=15290,SpellFamilyName=0,school=32;flag96 SpellFamilyFlags;struct Effect{float CalcRadius(Unit*)const{return 30;}};std::array<Effect,3>Effects;bool IsAffected(uint32,flag96 const&)const;unsigned GetSchoolMask()const{return school;}uint64 GetAllEffectsMechanicMask()const{return 0;}};
struct HealInfo{Unit*healer,*target;uint32 heal,effective=0;SpellInfo const*info;HealInfo(Unit*h,Unit*t,unsigned amount,SpellInfo const*i,unsigned):healer(h),target(t),heal(amount),info(i){}Unit*GetHealer()const{return healer;}Unit*GetTarget()const{return target;}SpellInfo const*GetSpellInfo()const{return info;}unsigned GetHeal()const{return heal;}void SetHeal(unsigned v){heal=v;}void SetEffectiveHeal(unsigned v){effective=v;}};
float scale=1,scriptScale=1;namespace LocalLevelScaling{unsigned HealReceivedFor(Unit*,Unit*,SpellInfo const*,unsigned n){return unsigned(n*scale);}}
struct Scripts{void ModifyHealReceived(Unit*,Unit*,unsigned&n,SpellInfo const*,Unit*){n=unsigned(n*scriptScale);}}scripts,*sScriptMgr=&scripts;
struct Unit{bool area=true,player=true;unsigned guid=1,max=1000,health=0,casts=0,logs=0,absorb=0;int partyAmount=0,selfAmount=0;std::set<unsigned>auras;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID()const{return guid;}unsigned GetMaxHealth()const{return max;}bool HasAura(unsigned id)const{return auras.contains(id);}void*GetAura(unsigned,unsigned){return nullptr;}bool IsControlledByPlayer()const{return player;}bool IsFullHealth()const{return health==max;}float GetHealthPct()const{return 100.f*health/max;}unsigned CountPctFromMaxHealth(unsigned pct){return max*pct/100;}int SpellBaseHealingBonusDone(unsigned)const{return 0;}unsigned SpellHealingBonusTaken(Unit*,SpellInfo const*,unsigned amount,unsigned)const{return amount;}void CastCustomSpell(Unit*target,unsigned id,int*party,int*self,void*,bool triggered,void*,AuraEffect const*){assert(target==this&&id==15290&&triggered);++casts;partyAmount=*party;selfAmount=*self;}void CalcHealAbsorb(HealInfo&info){info.heal-=std::min(info.target->absorb,info.heal);}static int DealHeal(Unit*,Unit*target,unsigned amount){unsigned gain=std::min(target->max-target->health,amount);target->health+=gain;return gain;}void SendHealSpellLog(HealInfo const&,bool){++logs;}int32 HealBySpell(HealInfo&,bool=false);};
namespace AscensionFreePick{bool Applies(Unit const*owner){return owner&&owner->area;}}
namespace AscensionMysticEnchant{bool GrantsActive(Unit*,unsigned){return false;}}
namespace AscensionBattlegroundCombat{unsigned ScaledOutput(Unit*,Unit*,unsigned n,void*,bool){return n;}}
namespace Acore{struct AnyFriendlyUnitInObjectRangeCheck{AnyFriendlyUnitInObjectRangeCheck(Unit*,Unit*,float){}};template<class T>struct UnitListSearcher{UnitListSearcher(Unit*,std::list<Unit*>&,T const&){}};}
namespace Cell{template<class T>void VisitObjects(Unit*,T&,float){}}
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}SpellInfo const*GetSpellInfo(unsigned id){return &rows[id];}}manager,*sSpellMgr=&manager;
struct DamageInfo{unsigned amount=100,school=32;unsigned GetDamage()const{return amount;}unsigned GetSchoolMask()const{return school;}};
struct ProcEventInfo{Unit*actor;SpellInfo*spell;DamageInfo*damage;SpellInfo const*GetSpellInfo()const{return spell;}DamageInfo*GetDamageInfo()const{return damage;}Unit*GetActor()const{return actor;}unsigned GetTypeMask()const{return 65536;}};
struct AuraEffect{int amount=10;int GetAmount()const{return amount;}unsigned GetId()const{return 15286;}};
struct Hook{unsigned count=0,effect=0,type=0;void operator+=(Hook const&r){++count;effect=r.effect;type=r.type;}};
#define PrepareAuraScript(...) public:
#define PrepareSpellScript(...) public:
#define AuraCheckProcFn(...) Hook{}
#define AuraEffectProcFn(method,effect,type) Hook{0,effect,type}
#define SpellObjectAreaTargetSelectFn(method,effect,type) Hook{0,effect,type}
bool helper=true;
struct AuraScript{virtual~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit*target=nullptr;unsigned casterGuid=1;bool prevented=false;Hook DoCheckProc,OnEffectProc;bool ValidateSpellInfo(std::initializer_list<unsigned>ids){return helper&&ids.size()==1&&*ids.begin()==15290;}Unit*GetTarget(){return target;}unsigned GetCasterGUID()const{return casterGuid;}void PreventDefaultAction(){prevented=true;}};
struct SpellScript{virtual~SpellScript()=default;virtual void Register(){}Unit*caster=nullptr;Hook OnObjectAreaTargetSelect;Unit*GetCaster(){return caster;}};
@NATIVE@
Unit owner;spell_pri_vampiric_embrace aura;DamageInfo damage;ProcEventInfo event{&owner,nullptr,&damage};
void Check(unsigned id,bool expected){event.spell=&manager.rows.at(id);damage.school=event.spell->school;assert(aura.CheckProc(event)==expected);}
int main(){@SETUP@ aura.target=&owner;assert(aura.Validate(nullptr));helper=false;assert(!aura.Validate(nullptr));helper=true;aura.Register();assert(aura.DoCheckProc.count==1&&aura.OnEffectProc.count==1&&aura.OnEffectProc.effect==0&&aura.OnEffectProc.type==4);@CASES@ event.spell=&manager.rows.at(8092);damage.school=32;assert(aura.CheckProc(event));Unit foreign;foreign.guid=2;event.actor=&foreign;assert(!aura.CheckProc(event));event.actor=&owner;damage.amount=0;assert(!aura.CheckProc(event));damage.amount=100;event.damage=nullptr;assert(!aura.CheckProc(event));event.damage=&damage;event.spell=nullptr;assert(!aura.CheckProc(event));event.spell=&manager.rows.at(8092);damage.school=4;assert(!aura.CheckProc(event));damage.school=32;SpellInfo area=*event.spell;area.SpellFamilyFlags.v[1]|=0x80000;event.spell=&area;assert(!aura.CheckProc(event));event.spell=&manager.rows.at(8092);
AuraEffect effect;for(unsigned maximum:{1u,19u,20u,1000u,100000u})for(unsigned amount:{0u,1u,100u,10000u,4294967295u})for(bool realm:{false,true}){owner.max=maximum;owner.area=realm;owner.casts=0;damage.amount=amount;aura.HandleProc(&effect,event);assert(aura.prevented&&owner.casts==unsigned(amount!=0));if(amount){uint64 raw=uint64(amount)*10/100;unsigned limit=realm?maximum/20:INT32_MAX;assert(owner.selfAmount==int(std::min<uint64>(raw,limit))&&owner.partyAmount==int(std::min<uint64>(raw/5,limit)));}}owner.area=true;owner.max=1000;
spell_pri_vampiric_embrace_target party;party.caster=&owner;party.Register();assert(party.OnObjectAreaTargetSelect.count==1&&party.OnObjectAreaTargetSelect.effect==0&&party.OnObjectAreaTargetSelect.type==20);std::list<WorldObject*>targets{&owner,&foreign,&owner};party.FilterTargets(targets);assert(targets.size()==1&&targets.front()==&foreign);
for(unsigned id:{15290u,63106u,12345u})for(bool realm:{false,true})for(float multiplier:{.5f,1.f,2.f}){SpellInfo info;info.Id=id;owner.area=realm;scale=1.5;scriptScale=multiplier;Unit target;target.max=10000;HealInfo heal{&owner,&target,1000,&info,32};int gain=owner.HealBySpell(heal);unsigned expected=unsigned(1500*multiplier);if(realm&&id!=12345)expected=50;assert(heal.heal==expected&&unsigned(gain)==expected&&heal.effective==expected&&owner.logs>0);}
scale=scriptScale=1;owner.area=true;SpellInfo info;info.Id=15290;Unit target;target.max=1000;target.health=990;target.absorb=10;HealInfo heal{&owner,&target,1000,&info,32};assert(owner.HealBySpell(heal)==10&&heal.heal==40&&heal.effective==10&&target.health==1000);}
