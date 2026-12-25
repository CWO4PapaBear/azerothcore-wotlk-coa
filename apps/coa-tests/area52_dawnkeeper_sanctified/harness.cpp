#include "Area52FollowupProcRules.h"
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr unsigned EFFECT_0=0,EFFECT_1=1,PROC_FLAG_DONE_PERIODIC=1,PROC_HIT_CRITICAL=2,MINUTE=60,IN_MILLISECONDS=1000,SPELL_MISS_NONE=0;
template<class T,class U>void AddPct(T&n,U p){n+=n*p/100;}
struct flag96{unsigned a=0,b=0,c=0;explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 const&o)const{return {a&o.a,b&o.b,c&o.c};}};
struct SpellInfo{unsigned Id=0,root=0,SpellFamilyName=0;flag96 SpellFamilyFlags;SpellInfo const*GetFirstRankSpell()const;bool IsAffected(uint32,flag96 const&)const;};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id)const{auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return &manager.rows.at(root);}
@AFFECTED@
struct Aura{bool removed=false;unsigned GetStackAmount()const{return 1;}void Remove(){removed=true;}int GetMaxDuration()const{return 10000;}void SetMaxDuration(int){}void SetDuration(int){}};
struct AuraEffect{Aura*base=nullptr;unsigned GetEffIndex()const{return 2;}int GetAmount()const{return 20;}Aura*GetBase()const{return base;}bool IsAffectedOnSpell(SpellInfo const*info)const{return info->IsAffected(@FAMILY@,flag96{@MASK@});}};
struct Unit{unsigned guid=7,calls=0,lastSpell=0;bool realm=true;std::map<unsigned,Aura>wards;AuraEffect effect;Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}unsigned GetLevel()const{return 80;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{if(id==900001)return root==635;if(id==900002)return root==760106;if(id==900003)return root==954500;auto*info=manager.GetSpellInfo(id);return info&&info->root==root;}bool HasAura(unsigned)const{return false;}Aura*GetAura(unsigned id,unsigned=0){return id==760192?&wards[7]:nullptr;}std::vector<unsigned>GetSpellInteractionOrigins(unsigned)const{return {};}AuraEffect*GetAuraEffect(unsigned id,unsigned,unsigned caster){auto i=wards.find(caster);if(id!=760192||i==wards.end()||i->second.removed)return nullptr;effect.base=&i->second;return &effect;}void CastSpell(Unit*target,unsigned id,bool,void*,AuraEffect const*){assert(id==760192||id==20362);lastSpell=id;++calls;target->wards[guid]={};}void CastCustomSpell(Unit*,unsigned,int*,int*,int*,bool,void*,AuraEffect const*){assert(false);}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct DamageInfo{unsigned GetDamage()const{return 1;}};
struct HealInfo{unsigned value=100;unsigned GetHeal()const{return value;}};
struct ProcEventInfo{HealInfo healing;Unit*actor,*target;SpellInfo const*info;unsigned type=0,hit=2;bool heal=true;Unit*GetActor()const{return actor;}Unit*GetActionTarget()const{return target;}SpellInfo const*GetSpellInfo()const{return info;}unsigned GetTypeMask()const{return type;}unsigned GetHitMask()const{return hit;}DamageInfo const*GetDamageInfo()const{return nullptr;}HealInfo const*GetHealInfo()const{return heal?&healing:nullptr;}};
struct Script{Unit*owner;unsigned id=760191;unsigned GetId()const{return id;}Unit*GetTarget()const{return owner;}void PreventDefaultAction(){}@METHODS@};
struct Spell{Unit*caster;SpellInfo const*info;Unit*GetCaster()const{return caster;}SpellInfo const*GetSpellInfo()const{return info;}};
struct TargetInfo{int damage=-1000;unsigned missCondition=0;};
struct Hook{@HOOK@};
constexpr unsigned BlindingLight=954500;struct HeroGate{Unit*owner;Unit*GetTarget(){return owner;}@HEROGATE@};
int main(){@SETUP@
Unit owner,target,foreign;foreign.guid=99;Script script{&owner};AuraEffect effect;ProcEventInfo event{{},&owner,&target,nullptr};Hook hook;
for(auto const&[id,info]:manager.rows)if(info.root==760106){event.info=&info;owner.calls=0;assert(script.CheckProc(event));script.HandleProc(&effect,event);assert(owner.calls==1&&target.wards.contains(7));}
event.info=&manager.rows.at(760106);event.type=1;assert(!script.CheckProc(event));event.type=0;event.actor=&foreign;assert(!script.CheckProc(event));event.actor=&owner;event.heal=false;assert(!script.CheckProc(event));event.heal=true;event.info=&manager.rows.at(635);assert(!script.CheckProc(event));
for(auto const&[id,info]:manager.rows)if(info.root==635||info.root==19750||info.root==25914){target.wards.clear();target.wards[7]={};target.wards[99]={};TargetInfo hit;Spell spell{&owner,&info};hook.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==-1200&&target.wards.at(7).removed&&!target.wards.at(99).removed);TargetInfo next;hook.OnSpellCalculatedTarget(&spell,&target,next);assert(next.damage==-1000);}
for(unsigned failure=0;failure<5;++failure){target.wards.clear();target.wards[7]={};TargetInfo hit;Spell spell{&owner,&manager.rows.at(635)};if(failure==0)hit.damage=1000;if(failure==1)hit.missCondition=1;if(failure==2)owner.realm=false;if(failure==3)spell.caster=&foreign;if(failure==4)spell.info=&manager.rows.at(585);hook.OnSpellCalculatedTarget(&spell,&target,hit);assert(!target.wards.at(7).removed);owner.realm=true;}
event.info=&manager.rows.at(760106);event.healing.value=0;assert(!script.CheckProc(event));event.healing.value=100;manager.rows[900002]={900002,900002,0,{}};event.info=&manager.rows.at(900002);assert(script.CheckProc(event));owner.calls=0;script.HandleProc(&effect,event);assert(owner.calls==1);manager.rows[900001]={900001,900001,0,{}};target.wards.clear();target.wards[7]={};Spell replacement{&owner,&manager.rows.at(900001)};TargetInfo hit;hook.OnSpellCalculatedTarget(&replacement,&target,hit);assert(hit.damage==-1200&&target.wards.at(7).removed);
manager.rows[954500]={954500,954500,10,{}};manager.rows[900003]={900003,900003,0,{}};Script sanctified{&owner,20361};HeroGate hero{&owner};event.type=0;event.actor=&owner;event.heal=false;for(unsigned id:{954500u,900003u}){event.info=&manager.rows.at(id);assert(hero.CheckProc(event)&&sanctified.CheckProc(event));owner.calls=0;sanctified.HandleProc(&effect,event);assert(owner.calls==1&&owner.lastSpell==20362);event.actor=&foreign;assert(!hero.CheckProc(event)&&!sanctified.CheckProc(event));event.actor=&owner;event.type=1;assert(!sanctified.CheckProc(event));event.type=0;}event.info=nullptr;assert(!hero.CheckProc(event)&&!sanctified.CheckProc(event));event.info=&manager.rows.at(635);assert(!hero.CheckProc(event)&&!sanctified.CheckProc(event));event.info=&manager.rows.at(954500);sanctified.id=20360;assert(!sanctified.CheckProc(event));
}
