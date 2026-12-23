
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <list>
#include <limits>
#include <map>
#include <set>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=unsigned;
enum SpellFamilyNames{SPELLFAMILY_WARLOCK=5,SPELLFAMILY_PRIEST=6};constexpr int EFFECT_0=0,SPELL_AURA_DUMMY=4,AURA_EFFECT_HANDLE_REAL=1;
struct SpellInfo{unsigned Id=86395;int min=6000,max=6000;SpellFamilyNames SpellFamilyName=SPELLFAMILY_WARLOCK;std::array<unsigned,3>SpellFamilyFlags{};int GetDuration()const{return min;}int GetMaxDuration()const{return max;}};
struct Unit;struct Aura{SpellInfo info;unsigned caster=1;int duration=6000;SpellInfo const*GetSpellInfo()const{return &info;}unsigned GetCasterGUID()const{return caster;}unsigned GetId()const{return info.Id;}int GetDuration()const{return duration;}};
struct AuraApplication{Aura*aura;Aura const*GetBase()const{return aura;}};
struct Unit{unsigned guid=1;bool player=true,active=true,alive=true;Unit*owner=nullptr;std::set<unsigned>tracked;std::map<unsigned,AuraApplication*>auras;Aura*harvest=nullptr;unsigned GetComboPoints(){return 0;}Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}bool IsAlive(){return alive;}unsigned GetGUID(){return guid;}auto const&GetSoulHarvestTargets(){return tracked;}auto const&GetAppliedAuras()const{return auras;}bool MatchesSpellInteraction(unsigned a,unsigned b){return a==b;}Unit*GetCharmerOrOwner(){return owner;}Aura const*GetAura(unsigned){return harvest;}bool HasAura(unsigned){return false;}int32 CalcSpellDuration(SpellInfo const*);};using Player=Unit;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->active;}}
std::map<unsigned,Unit*>world;namespace ObjectAccessor{Unit*GetUnit(Unit&,unsigned id){auto i=world.find(id);return i==world.end()?nullptr:i->second;}}
std::list<Unit*>nearby;namespace Acore{struct AnyUnfriendlyUnitInObjectRangeCheck{AnyUnfriendlyUnitInObjectRangeCheck(Unit*,Unit*,float){}};template<class T>struct UnitListSearcher{std::list<Unit*>&out;UnitListSearcher(Unit*,std::list<Unit*>&o,T&):out(o){}};}namespace Cell{template<class T>void VisitObjects(Unit*,T&s,float){s.out=nearby;}}
struct AuraEffect{};using AuraEffectHandleModes=int;struct Hook{template<class T>void operator+=(T){}};
struct AuraScript{Unit*target=nullptr;int maximum=6000,duration=6000;unsigned id=86395;Hook AfterEffectApply;Unit*GetTarget(){return target;}unsigned GetId(){return id;}int GetMaxDuration(){return maximum;}void SetMaxDuration(int v){maximum=v;}void SetDuration(int v){duration=v;}virtual void Register(){}};
#define PrepareAuraScript(x) public:
#define AuraEffectApplyFn(...) 0
@NATIVE@
int main()
{
 constexpr unsigned ids[]={172,980,348,589,2944};constexpr unsigned flags[]={2,1024,4,32768,33554432};
 for (unsigned kind=0;kind<5;++kind)for (unsigned count=0;count<=10;++count)
 {
  Unit caster;world.clear();nearby.clear();std::vector<Unit>targets(count);std::vector<Aura>auras(count);std::vector<AuraApplication>apps(count);
  for (unsigned i=0;i<count;++i){targets[i].guid=i+2;auras[i].info.Id=ids[kind];auras[i].info.SpellFamilyName=kind<3?SPELLFAMILY_WARLOCK:SPELLFAMILY_PRIEST;auras[i].info.SpellFamilyFlags[0]=flags[kind];apps[i].aura=&auras[i];targets[i].auras[ids[kind]]=&apps[i];world[i+2]=&targets[i];caster.tracked.insert(i+2);nearby.push_back(&targets[i]);}
  SpellInfo info;spell_dummyfix_warlock_soul_harvest script;script.target=&caster;script.maximum=caster.CalcSpellDuration(&info);script.duration=script.maximum;script.HandleApply(nullptr,0);
  int expected=std::min(24000,6000+3000*int(count));assert(script.maximum==expected&&script.duration==expected);
  Aura ownerAura;ownerAura.duration=script.duration;caster.harvest=&ownerAura;Unit pet;pet.player=false;pet.owner=&caster;SpellInfo petInfo;petInfo.Id=886395;assert(pet.CalcSpellDuration(&petInfo)==expected);
  caster.active=false;spell_dummyfix_warlock_soul_harvest legacy;legacy.target=&caster;legacy.HandleApply(nullptr,0);assert(legacy.maximum==expected);
 }
 Unit caster,target;target.guid=2;Aura one,two;one.info.Id=172;one.info.SpellFamilyFlags[0]=2;two.info.Id=980;two.info.SpellFamilyFlags[0]=1024;AuraApplication a{&one},b{&two};target.auras={{172,&a},{980,&b}};caster.tracked={2,999};world={{2,&target}};nearby={&target};SpellInfo info;
 assert(caster.CalcSpellDuration(&info)==9000);one.caster=2;two.caster=2;assert(caster.CalcSpellDuration(&info)==6000);one.caster=1;target.alive=false;assert(caster.CalcSpellDuration(&info)==6000);target.alive=true;target.auras.clear();assert(caster.CalcSpellDuration(&info)==6000);
}
