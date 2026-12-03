#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint32=std::uint32_t;
constexpr unsigned SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,ASCENSION_DIRECT_AP_COEFFICIENT_FLAT=20032;
struct SpellInfo{unsigned Id=0,family=5,a=1,b=0,c=0;};
struct AuraEffect{unsigned id=979723,misc=20032;int amount=15;unsigned GetId()const{return id;}unsigned GetMiscValue()const{return misc;}bool IsAffectedOnSpell(SpellInfo const*s)const{return s->family==5&&((s->a&1)||(s->b&32768));}};
struct Player;
struct Unit{std::vector<AuraEffect>effects;Player*modOwner=nullptr;virtual Player const*ToPlayer()const{return nullptr;}Unit const*GetSpellModOwner()const;int GetTotalAuraModifier(unsigned type,std::function<bool(AuraEffect const*)>p)const{assert(type==112);int amount=0;for(auto const&e:effects)if(p(&e))amount+=e.amount;return amount;}float GetSpellAttackPowerCoefficientFlatBonus(SpellInfo const*)const;float coefficient(SpellInfo const*spellProto,float baseApCoeff)const{@EXPRESSION@ return apCoeff;}virtual~Unit()=default;};
struct Player:Unit{bool area=true;std::map<unsigned,std::vector<unsigned>> origins;Player const*ToPlayer()const override{return this;}std::vector<unsigned>GetSpellInteractionOrigins(unsigned id)const{auto it=origins.find(id);return it==origins.end()?std::vector<unsigned>{}:it->second;}};
Unit const*Unit::GetSpellModOwner()const{return modOwner;}
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}}
struct Manager{std::map<unsigned,SpellInfo>spells;SpellInfo const*GetSpellInfo(unsigned id){auto it=spells.find(id);return it==spells.end()?nullptr:&it->second;}}mgr;Manager*sSpellMgr=&mgr;
@FUNCTION@
bool close(float a,float b){return std::abs(a-b)<0.000001f;}
int main(){Player p;SpellInfo bolt,seed{27285,5,0,32768,0},wrong{133,3,1,0,0},replacement{999999,3,0,0,0};bolt.Id=686;mgr.spells[686]=bolt;
for(unsigned copies=0;copies<=3;++copies){p.effects.clear();if(copies)p.effects.push_back({979723,20032,int(15*copies)});for(float base:{0.0f,0.2f,0.51f}){assert(close(p.coefficient(&bolt,base),base+0.15f*copies));assert(close(p.coefficient(&seed,base),base+0.15f*copies));assert(close(p.coefficient(&wrong,base),base));assert(close(p.coefficient(&replacement,base),base));p.origins[999999]={686};assert(close(p.coefficient(&replacement,base),base+0.15f*copies));p.area=false;assert(close(p.coefficient(&replacement,base),base));p.area=true;p.origins.clear();}}
p.effects={{979723,20032,45}};Unit pet;pet.modOwner=&p;assert(close(pet.GetSpellAttackPowerCoefficientFlatBonus(&bolt),0.45f));p.effects.clear();assert(close(p.coefficient(&bolt,0.2f),0.2f));assert(p.GetSpellAttackPowerCoefficientFlatBonus(nullptr)==0);p.effects={{979723,20033,15}};assert(p.GetSpellAttackPowerCoefficientFlatBonus(&bolt)==0);
@RANKS@
}
