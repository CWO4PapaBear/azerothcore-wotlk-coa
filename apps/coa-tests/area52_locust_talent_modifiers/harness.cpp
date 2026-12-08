#include <algorithm>
#include <cassert>
#include <cmath>
#include <initializer_list>
using uint32=unsigned;using int32=int;using T=float;
enum{SPELLMOD_FLAT=107,SPELLMOD_PCT=108,SPELLMOD_CRITICAL_CHANCE=7,SPELLMOD_THREAT=2,SPELLMOD_RANGE=3,SPELLMOD_CASTING_TIME=10,SPELLMOD_DURATION=1,SPELLMOD_GLOBAL_COOLDOWN=21,SPELLMOD_DAMAGE=0,SPELLMOD_DOT=22,SPELLMOD_COST=14};
struct Aura{bool IsUsingCharges(){return false;}int GetStackAmount(){return 1;}};
struct SpellModifier{int type,value,spellId,op;Aura*ownerAura=nullptr;};
namespace AscensionFreePick{bool enabled=true;bool Applies(void*){return enabled;}}
struct Unit{float distance=6;bool IsPlayer(){return false;}bool HealthBelowPct(int){return false;}};
struct Spell{struct Targets{Unit* target=nullptr;Unit* GetUnitTarget(){return target;}}m_targets;};
struct Player;
bool Area52ToxicAmmoApplies(Player*,Spell*,Unit const*);
namespace AscensionMysticEnchant{bool grants=true;bool GrantsActive(Player*,uint32){return grants;}}
bool AuraAlsoModifiesCastingTime(Aura*){return false;}
float CalculatePct(float base,float n){return base*n/100;}
bool close(float a,float b){return std::abs(a-b)<.0002;}
struct Player{bool aura=true;bool HasAura(uint32){return aura;}float GetDistance(Unit const* u){return u->distance;}bool MatchesSpellInteraction(int,int){return false;}bool HasSpellModApplied(SpellModifier*,void*){return true;}void ApplyModToSpell(SpellModifier*,void*){}
float calc(int op,float basevalue,std::initializer_list<SpellModifier> mods,Unit*victim=nullptr,Spell*spell=nullptr){float totalmul=1;int totalflat=0,shadowReach=0,similarRange=0,spellId=0;bool temporaryPet=false;@LAMBDA@ for(auto mod:mods)calculateSpellMod(&mod);@END@ return basevalue;}};
namespace Area52Locust{constexpr uint32 Locust=954044;@ACTIVE@}
@TOXIC@
int main(){Player player;@TESTS@ Unit near;near.distance=5;Unit far;far.distance=5.01;Spell shot;shot.m_targets.target=&far;
assert(close(player.calc(7,10,{{107,20,984673,7}},&far),30));
assert(close(player.calc(7,10,{{107,20,984673,7}},&near),10));
assert(close(player.calc(7,10,{{107,20,984673,7}}),10));
assert(close(player.calc(7,10,{{107,20,984673,7}},nullptr,&shot),30));
assert(close(player.calc(7,10,{{107,20,984673,7}},&near,&shot),10));
player.aura=false;assert(close(player.calc(7,10,{{107,20,984673,7}},&far),10));player.aura=true;
AscensionMysticEnchant::grants=false;assert(close(player.calc(7,10,{{107,20,984673,7}},&far),10));AscensionMysticEnchant::grants=true;
AscensionFreePick::enabled=false;assert(close(player.calc(7,10,{{107,20,984673,7}},&near),30));
}
