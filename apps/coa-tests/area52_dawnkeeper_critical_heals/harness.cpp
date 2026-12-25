#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr unsigned EFFECT_0=0,SPELL_SCHOOL_MASK_HOLY=2,PROC_FLAG_DONE_PERIODIC=1,PROC_HIT_CRITICAL=2;
constexpr unsigned SPELL_PRIEST_DIVINE_AEGIS=47753,SPELL_PALADIN_SHEATH_OF_LIGHT_HOT=54203,SPELLVALUE_BASE_POINT0=0,BASE_ATTACK=0;
#define ASSERT(x) assert(x)
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
struct SpellInfo{unsigned Id=139,school=2,ticks=3;bool area=false;unsigned GetSchoolMask()const{return school;}bool IsAffectingArea()const{return area;}unsigned GetMaxTicks()const{return ticks;}};
struct AuraEffect{int amount=20;int GetAmount()const{return amount;}};
struct Unit{bool realm=true;unsigned guid=7,level=80,health=10000;float absorbScale=1;int casts=0,last=0;std::map<unsigned,AuraEffect>shields;Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}unsigned GetLevel()const{return level;}unsigned GetMaxHealth()const{return health;}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned owner=0){if(owner){auto i=shields.find(owner);return i==shields.end()?nullptr:&i->second;}return shields.empty()?nullptr:&shields.begin()->second;}void CastCustomSpell(unsigned,unsigned,int amount,Unit*,bool,void*,AuraEffect const*){++casts;last=amount;}};
struct HealInfo{unsigned heal=1000,effective=1000;unsigned GetHeal()const{return heal;}unsigned GetEffectiveHeal()const{return effective;}};
struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;SpellInfo*info=nullptr;HealInfo*heal=nullptr;unsigned type=0,hit=2;Unit*GetActor()const{return actor;}Unit*GetProcTarget()const{return target;}Unit*GetActionTarget()const{return target;}SpellInfo const*GetSpellInfo()const{return info;}HealInfo*GetHealInfo()const{return heal;}unsigned GetTypeMask()const{return type;}unsigned GetHitMask()const{return hit;}};
struct Manager{SpellInfo hot;bool exists=true;SpellInfo const*GetSpellInfo(unsigned){return exists?&hot:nullptr;}SpellInfo const*AssertSpellInfo(unsigned){assert(exists);return &hot;}}manager,*sSpellMgr=&manager;
namespace Area52Dawnkeeper{float ModifiedAbsorbAmount(Unit const*t,SpellInfo const*,float amount){return amount*t->absorbScale;}}
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
namespace AscensionBattlegroundCombat{unsigned SharedTopLevel(Unit*,Unit*){return 0;}}
struct AuraScript{Unit*owner;bool prevented=false;Unit*GetTarget()const{return owner;}void PreventDefaultAction(){prevented=true;}};
struct Aegis:AuraScript{@AEGIS@};struct Sheath:AuraScript{@SHEATH@};
int main(){Unit owner,target,other;other.guid=99;SpellInfo spell;HealInfo heal;ProcEventInfo event{&owner,&target,&spell,&heal};Aegis aegis{{&owner}};Sheath sheath{{&owner}};
for(int rank:{8,9,10,14,15,16,18,20,22,24,26})for(bool area:{false,true})for(unsigned effective:{0u,400u,1000u}){AuraEffect effect{rank};spell.area=area;heal.effective=effective;target.shields.clear();target.health=10000;owner.casts=0;assert(aegis.CheckProc(event));aegis.HandleProc(&effect,event);int expected=int((effective+(1000-effective)*.25)*rank/100*(area?.5:1));assert(owner.casts==1&&owner.last==expected);owner.casts=0;assert(sheath.CheckProc(event));sheath.HandleProc(&effect,event);assert(owner.casts==1&&owner.last==int(1000.0*rank/100*(area?.5:1)/3));}
spell.area=false;heal.effective=1000;AuraEffect effect{20};target.health=1000;target.shields.clear();aegis.HandleProc(&effect,event);assert(owner.last==100);target.health=10000;target.shields[99]={900};aegis.HandleProc(&effect,event);assert(owner.last==200);target.shields[7]={950};aegis.HandleProc(&effect,event);assert(owner.last==1000);target.shields.clear();
event.type=1;assert(aegis.CheckProc(event)&&sheath.CheckProc(event));spell.Id=54203;assert(aegis.CheckProc(event)&&!sheath.CheckProc(event));spell.Id=139;event.type=0;
for(unsigned failure=0;failure<7;++failure){auto bad=event;SpellInfo info=spell;HealInfo h=heal;bad.info=&info;bad.heal=&h;if(failure==0)info.school=32;if(failure==1)bad.hit=1;if(failure==2)bad.info=nullptr;if(failure==3)bad.actor=&other;if(failure==4)bad.target=nullptr;if(failure==5)bad.heal=nullptr;if(failure==6)h.heal=0;assert(!aegis.CheckProc(bad)&&!sheath.CheckProc(bad));}
target.absorbScale=.7f;target.health=10000;target.shields.clear();for(int hit=1;hit<=8;++hit){aegis.HandleProc(&effect,event);int expected=std::min(1000,int(hit*200*.7f));assert(owner.last==expected);target.shields[7]={owner.last};}target.absorbScale=1;target.shields.clear();
owner.realm=false;heal.effective=0;target.health=1000;aegis.HandleProc(&effect,event);assert(owner.last==200);sheath.HandleProc(&effect,event);assert(owner.last==66);owner.realm=true;
manager.hot.ticks=0;owner.casts=0;sheath.HandleProc(&effect,event);assert(owner.casts==0);manager.hot.ticks=3;manager.exists=false;sheath.HandleProc(&effect,event);assert(owner.casts==0);
}
