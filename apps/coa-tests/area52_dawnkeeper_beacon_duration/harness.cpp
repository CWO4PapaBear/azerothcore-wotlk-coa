#include <cassert>
#include <cstdint>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct Aura{int duration=10000;bool removed=false;int GetDuration()const{return duration;}void SetDuration(int n){duration=n;}void Remove(){removed=true;}};
struct Unit{bool realm=true;unsigned guid=7;std::map<unsigned,Aura>beacons;Unit*ToPlayer(){return this;}unsigned GetGUID()const{return guid;}Aura*GetAuraOfRankedSpell(unsigned id,unsigned caster=0){if(id!=53563)return nullptr;if(caster){auto it=beacons.find(caster);return it==beacons.end()?nullptr:&it->second;}return beacons.empty()?nullptr:&beacons.begin()->second;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct SpellEffectInfo{unsigned MiscValue=53563;};
struct SpellInfo{unsigned Id=977990;SpellEffectInfo Effects[3];};
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget=nullptr,*m_caster=nullptr;SpellInfo*m_spellInfo=nullptr;int damage=@AMOUNT@;void EffectAscensionModifyAuraDuration(SpellEffIndex);};
@EFFECT@
int main(){Unit owner,target;SpellInfo info;Spell cast{1,&target,&owner,&info};target.beacons[7]={};target.beacons[99]={};cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(7).duration==40000&&target.beacons.at(99).duration==10000);cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(7).duration==70000);target.beacons.erase(7);cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(99).duration==10000);owner.realm=false;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(99).duration==40000);owner.realm=true;info.Id=123;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(99).duration==70000);info.Id=270663;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(99).duration==70000);info.Id=977990;target.beacons[7]={};cast.damage=-10000;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(7).removed);target.beacons[7]={};cast.effectHandleMode=0;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(7).duration==10000);cast.effectHandleMode=1;info.Effects[1].MiscValue=0;cast.EffectAscensionModifyAuraDuration(1);assert(target.beacons.at(7).duration==10000);}
