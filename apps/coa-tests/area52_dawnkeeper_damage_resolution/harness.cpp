
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using WeaponAttackType=int;using SpellDmgClass=int;using SpellGroup=unsigned;
constexpr int BASE_ATTACK=0,RANGED_ATTACK=2;
@CONSTANTS@
template<class T,class U>T&AddPct(T&v,U p){v=T(v*(1+p/100.f));return v;}
template<class T,class U>T CalculatePct(T v,U p){return T(v*p/100.f);}
struct Unit;using Player=Unit;
struct SpellInfo{uint32 Id=403,DmgClass=1,school=8;bool ignore=false,AscensionInheritsResolvedAmount=false;bool HasAttribute(unsigned)const{return ignore;}SpellSchoolMask GetSchoolMask()const{return SpellSchoolMask(school);}SpellInfo const*GetFirstRankSpell()const{return this;}};
struct AuraEffect{unsigned id=453314;int amount=50,misc=127,miscB=2;SpellInfo info;unsigned GetId()const{return id;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetMiscValueB()const{return miscB;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Manager{bool IsSpellMemberOfSpellGroup(unsigned,unsigned)const{return false;}}manager,*sSpellMgr=&manager;
struct AI{void OnCalculateSpellDamageReceived(int&,Unit*){}};
struct SpellNonMeleeDamage{Unit*target=nullptr;Unit*attacker=nullptr;unsigned schoolMask=8,HitInfo=0,blocked=0,cleanDamage=0,damage=0,absorb=0,resist=0;bool reflected=false;};
struct DamageInfo{SpellNonMeleeDamage&info;unsigned amount,absorb=0,resist=0;DamageInfo(SpellNonMeleeDamage&i,int,int,int):info(i),amount(i.damage){}unsigned GetAbsorb()const{return absorb;}unsigned GetResist()const{return resist;}unsigned GetDamage()const{return amount;}};
struct Scripts{void ModifySpellDamageTaken(Unit*,Unit*,int&,SpellInfo const*){}}scripts,*sScriptMgr=&scripts;
namespace Area52Worldforged{unsigned Bonus(Unit*,Unit*,SpellInfo const*,unsigned v){return v;}}
namespace AscensionFreePick{bool Applies(Unit const*);}
unsigned Area52CriticalBlockBonus(Unit*,Unit*,unsigned,unsigned){return 0;}
struct Unit{bool area=true,alive=true,block=false,criticalBlock=false,resilience=false;unsigned absorb=0,resist=0,blockValue=20;std::vector<AuraEffect const*>auras;
Unit const*ToPlayer()const{return this;}bool HasAura(unsigned)const{return false;}bool IsAlive()const{return alive;}unsigned GetCreatureTypeMask()const{return 1;}AI*GetAI(){return nullptr;}
int GetTotalAuraModifier(unsigned)const{return 0;}template<class F>int GetTotalAuraModifier(unsigned,F const&f)const{int sum=0;for(auto a:auras)if(f(a))sum+=a->GetAmount();return sum;}int GetTotalAuraModifierByMiscMask(unsigned,unsigned)const{return 0;}
int GetAscensionConditionalCombatModifier(Unit const*,SpellInfo const*,unsigned)const{return 0;}Player*GetSpellModOwner()const{return nullptr;}template<class T>void ApplySpellMod(unsigned,unsigned,T&){}
bool isSpellBlocked(Unit*v,SpellInfo const*,int){return v->block;}unsigned GetShieldBlockValue()const{return blockValue;}bool isBlockCritical()const{return criticalBlock;}bool CanApplyResilience()const{return resilience;}
static bool IsDamageReducedByArmor(unsigned mask,SpellInfo const*){return mask==1;}static unsigned CalcArmorReducedDamage(Unit*,Unit*,unsigned v,SpellInfo const*,int,int){return v*4/5;}static void ApplyResilience(Unit*,void*,int*v,bool,int){*v=*v*9/10;}
static void CalcAbsorbResist(DamageInfo&v){v.absorb=std::min(v.amount,v.info.target->absorb);v.amount-=v.absorb;v.resist=std::min(v.amount,v.info.target->resist);v.amount-=v.resist;}
int32 GetTotalCritDamageBonusAuraModifier(uint32,SpellDmgClass)const;static uint32 SpellCriticalDamageBonus(Unit const*,SpellInfo const*,uint32,Unit const*);void CalculateSpellDamageTaken(SpellNonMeleeDamage*,int32,SpellInfo const*,WeaponAttackType,bool);
};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
@NATIVE@
int main(){Unit caster,target;SpellInfo info;AuraEffect bonus;
for(unsigned school:{2,4,8,16,32,64,28})for(unsigned base:{0,1,2,99,100,1000}){info.school=school;for(bool enabled:{false,true})for(bool area:{false,true}){caster.area=area;caster.auras=enabled?std::vector<AuraEffect const*>{&bonus}:std::vector<AuraEffect const*>{};int critical=base/2;int scaled=area?critical+base:critical;if(enabled)scaled=int(scaled*1.5f);if(area)scaled-=base;assert(caster.SpellCriticalDamageBonus(&caster,&info,base,&target)==base+std::max(0,scaled));}}
caster.area=true;caster.auras={&bonus};info.school=8;assert(caster.SpellCriticalDamageBonus(&caster,&info,100,&target)==225);bonus.misc=4;assert(caster.SpellCriticalDamageBonus(&caster,&info,100,&target)==150);bonus.misc=127;
for(int type:{0,1,2,3}){assert(caster.GetTotalCritDamageBonusAuraModifier(8,type)==(type==1?50:0));}caster.auras.clear();assert(caster.GetTotalCritDamageBonusAuraModifier(8,1)==0);
for(unsigned cls:{0,1,2,3})for(bool crit:{false,true}){info.DmgClass=cls;info.school=cls>=2?1:8;SpellNonMeleeDamage event{&target,&caster,info.school};caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,crit);assert(event.damage==(cls>=2?(crit?160u:80u):(crit?150u:100u)));}
info.DmgClass=1;info.school=8;caster.auras={&bonus};target.absorb=25;target.resist=10;SpellNonMeleeDamage event{&target,&caster,8};caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,true);assert(event.damage==190&&event.absorb==25&&event.resist==10&&(event.HitInfo&SPELL_HIT_TYPE_CRIT));
caster.auras.clear();target.absorb=target.resist=0;caster.resilience=true;for(bool inherit:{false,true}){info.AscensionInheritsResolvedAmount=inherit;event={&target,&caster,8};caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,false);assert(event.damage==(inherit?100u:90u));}info.AscensionInheritsResolvedAmount=false;
for(bool reflected:{false,true}){event={&caster,&caster,8};event.reflected=reflected;caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,false);assert(event.damage==(reflected?90u:100u));}caster.resilience=false;
info.DmgClass=2;info.school=1;target.block=true;for(bool criticalBlock:{false,true}){target.criticalBlock=criticalBlock;event={&target,&caster,1};caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,true);assert(event.damage==(criticalBlock?120u:140u)&&event.cleanDamage==(criticalBlock?60u:40u));}
target.alive=false;event={&target,&caster,8};caster.CalculateSpellDamageTaken(&event,100,&info,BASE_ATTACK,false);assert(event.damage==0);target.alive=true;caster.CalculateSpellDamageTaken(&event,-1,&info,BASE_ATTACK,false);assert(event.damage==0);
target=Unit{};caster=Unit{};info=SpellInfo{};@CASES@
}
