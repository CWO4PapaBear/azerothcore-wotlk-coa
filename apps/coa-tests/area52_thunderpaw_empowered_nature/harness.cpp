#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <string>
#include <vector>
using uint32=std::uint32_t;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELL_AURA_DUMMY=42;
constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK=4;
struct SpellInfo{uint32 Id=0;uint32 GetRank()const{return Id==30798?1:Id==830798?2:3;}};
struct AuraEffect{uint32 id=30798;SpellInfo info{30798};uint32 GetId()const{return info.Id;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Unit;using Player=Unit;
struct Unit{
 bool player=true,area=true,world=true,active=true,talent=true;uint32 guid=1,rank=1;AuraEffect aura;
 struct Cast{Unit*target;uint32 id;bool triggered;AuraEffect const*effect;};std::vector<Cast>casts;
 Unit*ToPlayer(){return player?this:nullptr;}bool IsInWorld()const{return world;}uint32 GetGUID()const{return guid;}
 AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(uint32 id,int)const{assert(id==30798);return talent?&aura:nullptr;}
 bool HasActiveSpell(uint32 id)const{assert(id==aura.info.Id);return active;}
 void CastSpell(Unit*target,uint32 id,bool triggered,void*,AuraEffect const*effect){casts.push_back({target,id,triggered,effect});}
};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
struct Manager{uint32 GetSpellRank(uint32 id)const{return id==30798?1:id==830798?2:0;}}manager,*sSpellMgr=&manager;
namespace Area52Thunderpaw{
@RANK@
}
struct DamageInfo{Unit*victim=nullptr;uint32 damage=1;SpellInfo const*spell=nullptr;Unit*GetVictim(){return victim;}uint32 GetDamage(){return damage;}SpellInfo const*GetSpellInfo(){return spell;}};
struct ProcEventInfo{Unit*actor=nullptr;DamageInfo*hit=nullptr;SpellInfo const*spell=nullptr;uint32 mask=4;Unit*GetActor(){return actor;}DamageInfo*GetDamageInfo(){return hit;}SpellInfo const*GetSpellInfo(){return spell;}uint32 GetTypeMask(){return mask;}};
struct Hook{std::string name;int effect=-1,aura=-1;};struct Hooks{std::vector<Hook>values;void operator+=(Hook hook){values.push_back(hook);}};
struct AuraScript{
 Unit*target=nullptr;uint32 caster=1;bool prevented=false,valid=true;Hooks DoCheckProc,OnEffectProc;
 Unit*GetTarget(){return target;}uint32 GetCasterGUID(){return caster;}void PreventDefaultAction(){prevented=true;}
 bool ValidateSpellInfo(std::initializer_list<uint32> ids){assert((std::vector<uint32>(ids)==std::vector<uint32>{965987,30798,830798}));return valid;}
 virtual~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}
};
#define PrepareAuraScript(name) public:
#define AuraCheckProcFn(name) Hook{#name}
#define AuraEffectProcFn(name,effect,aura) Hook{#name,effect,aura}
@NATIVE@
int main()
{
 Unit player,victim;victim.guid=2;DamageInfo damage{&victim,42,nullptr};ProcEventInfo event{&player,&damage,nullptr,4};
 aura_area52_thunderpaw_electrified script;script.target=&player;AuraEffect effect;
 script.Register();assert(script.DoCheckProc.values.size()==1&&script.OnEffectProc.values.size()==1);
 assert(script.DoCheckProc.values[0].name=="aura_area52_thunderpaw_electrified::Check");
 assert(script.OnEffectProc.values[0].name=="aura_area52_thunderpaw_electrified::Strike");
 assert(script.OnEffectProc.values[0].effect==1&&script.OnEffectProc.values[0].aura==42);
 assert(script.Validate(nullptr));script.valid=false;assert(!script.Validate(nullptr));script.valid=true;
 for(uint32 rank:{30798u,830798u}){
  player.aura.info.Id=rank;assert(script.Check(event));script.Strike(&effect,event);assert(script.prevented);
  auto cast=player.casts.back();assert(cast.target==&victim&&cast.id==965987&&cast.triggered&&cast.effect==&effect);
 }
 assert(player.casts.size()==2);
 for(uint32 id:{6807u,6808u,965987u,987622u,987623u,403u}){
  SpellInfo spell{id};event.spell=&spell;assert(!script.Check(event));event.spell=nullptr;
  damage.spell=&spell;assert(!script.Check(event));damage.spell=nullptr;
 }
 for(uint32 mask:{0u,16u,64u,65536u}){event.mask=mask;assert(!script.Check(event));}event.mask=4;
 event.actor=&victim;assert(!script.Check(event));event.actor=&player;
 event.hit=nullptr;assert(!script.Check(event));event.hit=&damage;
 damage.victim=nullptr;assert(!script.Check(event));damage.victim=&player;assert(!script.Check(event));damage.victim=&victim;
 damage.damage=0;assert(!script.Check(event));damage.damage=42;
 script.caster=2;assert(!script.Check(event));script.caster=1;
 player.talent=false;assert(!script.Check(event));player.talent=true;
 player.active=false;assert(!script.Check(event));player.active=true;
 player.world=false;assert(!script.Check(event));player.world=true;
 player.area=false;assert(!script.Check(event));player.area=true;
 player.player=false;assert(!script.Check(event));player.player=true;
 player.aura.info.Id=1;assert(!script.Check(event));player.aura.info.Id=30798;
 assert(script.Check(event));assert(player.casts.size()==2);
}
