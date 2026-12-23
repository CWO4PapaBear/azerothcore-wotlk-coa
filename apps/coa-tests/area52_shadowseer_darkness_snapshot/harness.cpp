#include <cassert>
#include <cstdint>
#include <map>
#include <algorithm>
#include <limits>
#include <set>
using int64=std::int64_t;using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;
constexpr unsigned EFFECT_1=1,EFFECT_2=2,PRIEST_MIND_BLAST_FLAG0=0,MIND_SHOCK=965738;constexpr int MIND_SHOCK_DAMAGE_PCT=30;
struct AuraEffect{int GetAmount()const{return 25;}};struct SpellInfo{unsigned Id=8092;};
struct Unit{bool player=true,area=true,buff=true,foreign=false,pvp=false;Unit*ToPlayer(){return player?this:nullptr;}bool HasAura(unsigned id)const{return id==965738&&buff;}bool HasAura(unsigned id,unsigned owner)const{return HasAura(id)&&owner==1&&!foreign;}unsigned GetGUID()const{return 1;}bool IsCharmedOwnedByPlayerOrPlayer()const{return pvp;}bool MatchesSpellInteraction(unsigned id,unsigned root)const{static std::set<unsigned>ranks{8092,8102,8103,8104,8105,8106,10945,10946,10947,25372,25375,48126,48127,990001};return root==8092?ranks.contains(id):root==17877&&id==17877;}AuraEffect const*GetAuraEffect(unsigned,unsigned)const{return nullptr;}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*unit){return unit&&unit->area;}}
struct TargetInfo{int damage=1000,damageBeforeTakenMods=1500;float area52AgilityCriticalDamage=500;};
struct Spell{Unit*m_caster;SpellInfo const*m_spellInfo;bool triggered=false;std::map<unsigned,unsigned>values;Unit*GetCaster(){return m_caster;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool IsTriggered()const{return triggered;}unsigned GetScriptValue(unsigned id)const{auto i=values.find(id);return i==values.end()?0:i->second;}void SetScriptValue(unsigned id,unsigned amount){values[id]=amount;}void Snapshot(){
@SNAPSHOT@
}};
namespace Area52Shadowseer{constexpr unsigned Darkness=965738,Mindburn=977859;bool MindburnActive(Unit*){return false;}bool Matches(Unit*unit,SpellInfo const*info,unsigned root){return unit&&info&&unit->MatchesSpellInteraction(info->Id,root);}}
struct Script{
@HIT@
};
bool IsPriestSpell(SpellInfo const*info,unsigned,unsigned){Unit unit;return unit.MatchesSpellInteraction(info->Id,8092);}template<class T>void AddPct(T&value,int pct){value+=value*pct/100;}
void Legacy(Unit*attacker,SpellInfo const*info,int&damage){
@LEGACY@
}
int main(){Script script;for(unsigned id:{8092u,8102u,8103u,8104u,8105u,8106u,10945u,10946u,10947u,25372u,25375u,48126u,48127u,990001u}){Unit owner,target;SpellInfo info{id};Spell spell{&owner,&info,false,{}};spell.Snapshot();owner.buff=false;TargetInfo hit;script.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==1300&&hit.damageBeforeTakenMods==1950&&hit.area52AgilityCriticalDamage==650);owner.buff=true;int legacy=1000;Legacy(&owner,&info,legacy);assert(legacy==1000);}for(unsigned mode=0;mode<6;++mode){Unit owner,target;SpellInfo info;Spell spell{&owner,&info,false,{}};if(mode==0)owner.buff=false;if(mode==1)owner.foreign=true;if(mode==2)owner.area=false;if(mode==3)spell.triggered=true;if(mode==4)info.Id=686;if(mode==5)owner.player=false;spell.Snapshot();TargetInfo hit;script.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==1000&&hit.damageBeforeTakenMods==1500&&hit.area52AgilityCriticalDamage==500);}Unit owner,target;SpellInfo info;Spell spell{&owner,&info,false,{}};spell.Snapshot();TargetInfo zero;zero.damage=0;script.OnSpellCalculatedTarget(&spell,&target,zero);assert(zero.damage==0);owner.area=false;int legacy=1000;Legacy(&owner,&info,legacy);assert(legacy==1300);}
