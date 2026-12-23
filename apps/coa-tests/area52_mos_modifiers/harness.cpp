#include <algorithm>
#include <cassert>
#include <cmath>
#include <initializer_list>
using int32=int;using T=float;
enum{SPELLMOD_FLAT=107,SPELLMOD_PCT=108,SPELLMOD_CRITICAL_CHANCE=7,SPELLMOD_THREAT=2,SPELLMOD_RANGE=5,SPELLMOD_CASTING_TIME=10,SPELLMOD_DURATION=1,SPELLMOD_GLOBAL_COOLDOWN=21,SPELLMOD_DAMAGE=0,SPELLMOD_DOT=22,SPELLMOD_COST=14,SPELLMOD_DAMAGE_VS_PLAYERS=36,SPELLMOD_DAMAGE_VS_CREATURES=38,EFFECT_0=0};
struct Aura{bool IsUsingCharges(){return false;}int GetStackAmount(){return 1;}};
struct SpellModifier{int type,value,spellId,op;Aura*ownerAura=nullptr;};
namespace AscensionFreePick{bool Applies(void*){return true;}float LoneWolfDamageMultiplier(void*,void const*){return 1;}}
struct Unit{bool IsControlledByPlayer(){return false;}bool IsPlayer(){return false;}bool HealthBelowPct(int){return false;}};
bool AuraAlsoModifiesCastingTime(Aura*){return false;}
float CalculatePct(float base,float n){return base*n/100;}
bool close(float a,float b){return std::abs(a-b)<.0002;}
struct SpellInfo{struct Effect{int CalcValue(void*)const{return 0;}};Effect Effects[3];};
struct Manager{SpellInfo const* GetSpellInfo(unsigned){return nullptr;}} manager;auto sSpellMgr=&manager;
bool Area52ToxicAmmoApplies(void*,void*,void*){return true;}
struct Player{bool IsFriendlyTo(Unit*){return false;}bool MatchesSpellInteraction(int,int){return false;}bool HasSpellModApplied(SpellModifier*,void*){return true;}void ApplyModToSpell(SpellModifier*,void*){}
float calc(int op,float basevalue,std::initializer_list<SpellModifier> mods){float totalmul=1;int totalflat=0,shadowReach=0,similarRange=0,spellId=0;Unit*victim=nullptr;void*spell=nullptr;[[maybe_unused]] void*spellInfo=nullptr;[[maybe_unused]] float*extraDamage=nullptr;bool temporaryPet=false;@LAMBDA@ for(auto mod:mods)calculateSpellMod(&mod);@END@ return basevalue;}};
int main(){Player player;@TESTS@}
