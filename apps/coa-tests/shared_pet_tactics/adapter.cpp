#include <algorithm>
#include <cassert>
#include <list>
#include <vector>
#include <utility>
using uint32=unsigned;
using uint8=unsigned char;
enum {HUNTER_PET,UNIT_STATE_STUNNED,ASSISTANCE_MOTION_TYPE,FLEEING_MOTION_TYPE,TIMED_FLEEING_MOTION_TYPE,SPELL_AURA_MOD_FEAR,CURRENT_GENERIC_SPELL,CURRENT_CHANNELED_SPELL,SPELL_STATE_FINISHED,TRIGGERED_NONE};
struct SpellInfo {unsigned Id;bool CanBeUsedInCombat() const{return true;}};
struct Unit;
static bool castable=true,enabled=true;
struct Spell {
 SpellInfo const* info;static inline int alive=0;
 Spell(Unit*,SpellInfo const* i,int):info(i){++alive;}
 ~Spell(){--alive;}
 void LoadScripts(){}
 bool CanAutoCast(Unit*);int getState(){return 0;}
 int total=2000,left=500;
 int GetCastTime(){return total;}int GetCastTimeRemaining(){return left;}
};
struct Unit {
 bool player=false,immune=false,assist=false,cc=false,engaged=true,bleed=false,fear=false;
 int motion=-1,cd=0,gcd=0;unsigned entry=230020;float hp=100;
 Unit* victim=nullptr;Spell* cast=nullptr;
 std::vector<unsigned> actions{987503,987502,987501,987505};
 unsigned GetEntry(){return entry;}bool IsPet(){return true;} Unit* ToPet(){return this;}
 int getPetType(){return HUNTER_PET;}bool IsPlayer(){return player;}Unit* ToPlayer(){return this;}
 int GetPetAutoSpellSize(){return actions.size();}unsigned GetPetAutoSpellOnPos(int i){return actions[i];}
 Unit* GetCharmInfo(){return this;}Unit& GetGlobalCooldownMgr(){return *this;}
 bool HasGlobalCooldown(SpellInfo const*){return gcd;}bool HasSpellCooldown(unsigned i){return unsigned(cd)==i;}
 Unit* GetVictim(){return victim;}float GetHealthPct(){return hp;}
 bool IsCharmedOwnedByPlayerOrPlayer(){return player;}bool HasUnitState(int){return false;}
 Unit* ToCreature(){return this;}bool HasSearchedAssistance(){return assist;}
 Unit* GetMotionMaster(){return this;}int GetCurrentMovementGeneratorType(){return motion;}
 bool HasAuraType(int){return fear;}Spell* GetCurrentSpell(int i){return i==CURRENT_GENERIC_SPELL?cast:nullptr;}
 bool IsImmunedToSpell(SpellInfo const*,Unit*){return immune;}
 bool IsWithinDistInMap(Unit*,float){return true;}int GetGUID(){return 1;}
 bool HasAura(unsigned,int){return bleed;}bool IsValidAttackTarget(Unit*){return true;}
 bool IsInCombatWith(Unit*){return engaged;}bool HasBreakableByDamageCrowdControlAura(){return cc;}
};
using Creature=Unit;
bool Spell::CanAutoCast(Unit* u){return castable&&((info->Id==987503)==u->player || info->Id==987501);}
namespace AscensionFreePick{bool Applies(Unit*){return enabled;}}
namespace Acore{
 struct AnyUnfriendlyUnitInObjectRangeCheck{AnyUnfriendlyUnitInObjectRangeCheck(Unit*,Unit*,float){}};
 template<typename C>struct UnitListSearcher{UnitListSearcher(Unit*,std::list<Unit*>& v,C&):units(v){} std::list<Unit*>& units;};
}
std::list<Unit*> around;
namespace Cell{void VisitObjects(Unit*,auto& search,float){search.units=around;}}
struct Manager{SpellInfo const* GetSpellInfo(unsigned id){static SpellInfo s[6];s[id%6].Id=id;return &s[id%6];}}mgr;
auto sSpellMgr=&mgr;
bool CanAttack(Unit*,SpellInfo const*){return true;}
@POLICY@
unsigned choose(Unit* me,Unit* owner,bool m_opened=false){
 uint32 m_areaCheck=0;
 @DISPATCH@
 }
 unsigned result=bestScore?targetSpellStore.at(bestIndex).second->info->Id:0;
 for(auto& x:targetSpellStore)delete x.second;
 return result;
}
int main(){
 Unit pet,owner,enemy,extra;owner.player=true;pet.victim=&enemy;
 assert(choose(&pet,&owner)==987501);
 assert(choose(&pet,&owner,true)==987502);
 enemy.bleed=true;assert(choose(&pet,&owner,true)==987501);
 around={&extra};assert(choose(&pet,&owner,true)==987502);
 extra.cc=true;assert(choose(&pet,&owner,true)==987501);
 extra.cc=false;extra.engaged=false;assert(choose(&pet,&owner,true)==987501);
 owner.hp=79;assert(choose(&pet,&owner)==987503);
 enemy.assist=true;enemy.motion=ASSISTANCE_MOTION_TYPE;assert(choose(&pet,&owner)==987505);
 enemy.motion=FLEEING_MOTION_TYPE;enemy.fear=true;assert(choose(&pet,&owner)==987503);
 {Spell cast(&enemy,nullptr,0);enemy.cast=&cast;assert(choose(&pet,&owner)==987505);
 enemy.immune=true;assert(choose(&pet,&owner)==987503);
 enemy.immune=false;owner.hp=49;assert(choose(&pet,&owner)==987503);
 enemy.player=true;owner.hp=100;assert(choose(&pet,&owner)==987501);enemy.cast=nullptr;}
 enemy.player=false;pet.gcd=1;assert(!choose(&pet,&owner));pet.gcd=0;
 pet.cd=987501;assert(!choose(&pet,&owner));pet.cd=0;
 castable=false;assert(!choose(&pet,&owner));castable=true;
 enabled=false;assert(!choose(&pet,&owner));enabled=true;
 pet.entry=13130038;assert(!choose(&pet,&owner));
 pet.entry=230020;pet.actions={987503};assert(!choose(&pet,&owner));
 assert(Spell::alive==0);
}
