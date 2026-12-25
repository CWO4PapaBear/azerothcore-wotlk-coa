#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
enum{SPELL_CAST_OK=0,TARGET_CHECK_ENEMY=1,TARGET_CHECK_ALLY=2,TARGET_CHECK_PARTY=3,TARGET_CHECK_RAID_CLASS=4,TARGET_CHECK_RAID=5,TARGET_CHECK_CORPSE=6,TARGET_CHECK_ENTRY=7,TARGET_REFERENCE_TYPE_SRC=1,TARGET_REFERENCE_TYPE_DEST=2,TARGET_REFERENCE_TYPE_TARGET=3,TARGET_REFERENCE_TYPE_CASTER=4};
struct Unit;struct Creature;struct Corpse;
struct Position{float x=0,y=0,z=0;float GetPositionX()const{return x;}float GetPositionY()const{return y;}float GetPositionZ()const{return z;}};
struct GameObject{bool IsInRange3d(float,float,float,float){return true;}};
struct WorldObject:Position{Unit*unit=nullptr;bool valid=true;Unit*ToUnit(){return unit;}Corpse*ToCorpse(){return nullptr;}Creature*ToCreature(){return nullptr;}bool IsGameObject(){return false;}GameObject*ToGameObject(){return nullptr;}float GetExactDist(Position const*p){return std::sqrt((x-p->x)*(x-p->x)+(y-p->y)*(y-p->y)+(z-p->z)*(z-p->z));}float GetExactDist2d(Position const*p){return std::sqrt((x-p->x)*(x-p->x)+(y-p->y)*(y-p->y));}bool IsWithinDist3d(Position const*p,float n){return GetExactDist(p)<=n;}};
struct Unit:WorldObject{bool friendly=true,party=true,raid=true,totem=false,guardian=false,controlled=true;unsigned klass=2;Unit(){unit=this;}bool IsTotem(){return totem;}bool IsGuardian(){return guardian;}bool IsControllableGuardian(){return controlled;}bool _IsValidAttackTarget(Unit*t,void const*){return !t->friendly;}bool _IsValidAssistTarget(Unit*t,void const*){return t->friendly;}bool IsInPartyWith(Unit*t){return t->party;}bool IsInRaidWith(Unit*t){return t->raid;}unsigned getClass(){return klass;}bool IsFriendlyTo(Unit*t){return t->friendly;}bool IsControlledByPlayer()const{return controlled;}float GetCombatReach()const{return 0;}};using Player=Unit;
struct Corpse{unsigned GetOwnerGUID(){return 1;}};
namespace ObjectAccessor{Player*FindPlayer(unsigned){return nullptr;}}
struct CreatureImmunities{bool ImmuneAoE=false,ImmuneChain=false;};
struct Creature{bool IsAvoidingAOE(){return false;}struct Template{unsigned CreatureImmunitiesId=0;}value;Template*GetCreatureTemplate(){return &value;}};
struct Manager{CreatureImmunities const*GetCreatureImmunities(unsigned){return nullptr;}}manager,*sSpellMgr=&manager;
struct SpellInfo{int CheckTarget(Unit*,WorldObject*t,bool)const{return t->valid?0:1;}};
struct ConditionSource{WorldObject*mConditionTargets[1];};
struct Conditions{bool pass=true;bool IsObjectMeetToConditions(ConditionSource&,int){return pass;}}conditions,*sConditionMgr=&conditions;
namespace Acore{enum class WorldObjectSpellAreaTargetSearchReason{Area,Chain};
struct WorldObjectSpellTargetCheck{Unit*_caster,*_referer;SpellInfo const*_spellInfo;unsigned _targetSelectionType;ConditionSource*_condSrcInfo=nullptr;int*_condList=nullptr;bool operator()(WorldObject*);};
struct WorldObjectSpellAreaTargetCheck:WorldObjectSpellTargetCheck{float _range=30;Position const*_position;WorldObjectSpellAreaTargetSearchReason _searchReason=WorldObjectSpellAreaTargetSearchReason::Area;unsigned _referenceType=TARGET_REFERENCE_TYPE_CASTER;bool operator()(WorldObject*);};
@METHODS@
}
int main(){Unit caster,target;SpellInfo info;Acore::WorldObjectSpellAreaTargetCheck check;check._caster=&caster;check._referer=&caster;check._spellInfo=&info;check._position=&caster;check._targetSelectionType=TARGET_CHECK_PARTY;
 for(float radius:{@RADII@}){check._range=radius;target.x=radius-.001f;assert(check(&target));target.x=radius;assert(check(&target));target.x=radius+.001f;assert(!check(&target));target.x=0;target.z=radius+.001f;assert(!check(&target));target.z=0;}
 assert(check(&target));target.party=false;assert(!check(&target));target.party=true;target.totem=true;assert(!check(&target));target.totem=false;target.guardian=true;target.controlled=false;assert(!check(&target));target.controlled=true;assert(check(&target));target.guardian=false;target.friendly=false;assert(!check(&target));check._targetSelectionType=TARGET_CHECK_ENEMY;assert(check(&target));target.friendly=true;assert(!check(&target));check._targetSelectionType=TARGET_CHECK_ALLY;assert(check(&target));check._targetSelectionType=TARGET_CHECK_RAID;target.raid=false;assert(!check(&target));target.raid=true;assert(check(&target));check._targetSelectionType=TARGET_CHECK_RAID_CLASS;target.klass=1;assert(!check(&target));target.klass=2;assert(check(&target));target.valid=false;assert(!check(&target));target.valid=true;ConditionSource source;int list=0;check._condSrcInfo=&source;check._condList=&list;assert(check(&target));assert(source.mConditionTargets[0]==&target);conditions.pass=false;assert(!check(&target));
}
