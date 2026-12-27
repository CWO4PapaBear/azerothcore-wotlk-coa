#include <cassert>
#include <cstdint>
#include <map>
#include <utility>
using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=unsigned;
constexpr unsigned EFFECT_0=0,PROC_FLAG_DONE_PERIODIC=1,SPELL_PALADIN_BEACON_OF_LIGHT_AURA=53563,SPELL_PALADIN_BEACON_OF_LIGHT_HL=53652,SPELL_PALADIN_BEACON_OF_LIGHT_FOL=53653,SPELL_PALADIN_BEACON_OF_LIGHT_HS=53654,SPELL_PALADIN_HOLY_LIGHT_R1=635,SPELL_PALADIN_FLASH_OF_LIGHT_R1=19750,SPELLVALUE_BASE_POINT0=0;
template<class T,class U>auto CalculatePct(T n,U p){return n*p/100;}
template<class T,class U>void AddPct(T&n,U p){n+=CalculatePct(n,p);}
struct SpellInfo{unsigned Id=0,root=0;SpellInfo const*GetFirstRankSpell()const;};
struct Manager{std::map<unsigned,SpellInfo>rows;unsigned GetSpellTwinSource(unsigned id)const{return id;}unsigned GetFirstSpellInChain(unsigned id)const{return rows.at(id).root;}}manager,*sSpellMgr=&manager;
SpellInfo const*SpellInfo::GetFirstRankSpell()const{return &manager.rows.at(root);}
struct AuraEffect{int amount=40;int GetAmount()const{return amount;}};
struct Unit{unsigned guid=7,calls=0,spell=0;int amount=0;bool realm=true,raid=true;Unit*recipient=nullptr;std::map<unsigned,unsigned>beacons;std::map<unsigned,AuraEffect>stacks;Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}bool IsInRaidWith(Unit*u)const{return u->raid;}bool HasAura(unsigned id,unsigned caster)const{return id==53563&&beacons.contains(caster);}AuraEffect const*GetAuraEffect(unsigned id,unsigned,unsigned caster){auto it=stacks.find(caster);return id==986035&&it!=stacks.end()?&it->second:nullptr;}void CastCustomSpell(unsigned id,unsigned,int n,Unit*target,bool,void*,AuraEffect const*,unsigned caster){assert(caster==guid);++calls;spell=id;amount=n;recipient=target;}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct HealInfo{Unit*target;unsigned heal=1500,before=1000;Unit*GetTarget()const{return target;}unsigned GetHeal()const{return heal;}unsigned GetHealBeforeTakenMods()const{return before;}};
struct ProcEventInfo{Unit*actor;HealInfo*heal;SpellInfo const*info;unsigned type=0;Unit*GetActor()const{return actor;}HealInfo*GetHealInfo()const{return heal;}SpellInfo const*GetSpellInfo()const{return info;}unsigned GetTypeMask()const{return type;}};
struct Script{Unit*target;Unit*beacon;Unit*GetTarget()const{return target;}Unit*GetCaster()const{return beacon;}void PreventDefaultAction(){}@METHODS@};
int main(){@SETUP@
Unit owner,ally,beacon;owner.guid=7;ally.guid=8;beacon.guid=9;beacon.beacons[7]=1;HealInfo heal{&ally};ProcEventInfo event{&owner,&heal,nullptr};Script script{&ally,&beacon};AuraEffect effect;
for(auto const&[id,info]:manager.rows)if(info.root==635||info.root==19750||info.root==25914||id==596||id==33110){event.info=&info;for(int stacks:{0,20,40,60}){owner.stacks.clear();owner.stacks[99]={60};if(stacks)owner.stacks[7]={stacks};owner.calls=0;assert(script.CheckProc(event));script.HandleProc(&effect,event);assert(owner.calls==1&&owner.recipient==&beacon&&owner.amount==1000*(40+40*stacks/100)/100);assert(owner.spell==(info.root==635?53652u:info.root==19750?53653u:53654u));}}
event.info=&manager.rows.at(635);owner.calls=0;beacon.beacons.clear();beacon.beacons[99]=1;script.HandleProc(&effect,event);assert(owner.calls==0);beacon.beacons[7]=1;
ally.beacons[7]=1;assert(!script.CheckProc(event));ally.beacons.clear();ally.beacons[99]=1;assert(script.CheckProc(event));
ally.raid=false;assert(!script.CheckProc(event));ally.raid=true;heal.heal=0;assert(!script.CheckProc(event));heal.heal=1500;event.type=1;assert(!script.CheckProc(event));event.type=0;
for(unsigned id:{53652u,53653u,53654u,979200u,270665u,986085u}){manager.rows[id]={id,id};event.info=&manager.rows.at(id);assert(!script.CheckProc(event));}
owner.realm=false;assert(script.CheckProc(event));owner.stacks[7]={60};owner.calls=0;event.info=&manager.rows.at(635);script.HandleProc(&effect,event);assert(owner.calls==1&&owner.amount==400);
}
