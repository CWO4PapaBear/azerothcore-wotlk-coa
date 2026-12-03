#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint32=std::uint32_t;
constexpr int SPELL_ATTR0_NOT_IN_COMBAT_ONLY_PEACEFUL=0x10000000,SPELL_EFFECT_RESURRECT=18,SPELL_EFFECT_RESURRECT_NEW=113,SPELL_FAILED_AFFECTING_COMBAT=1,SPELL_FAILED_TARGET_CANNOT_BE_RESURRECTED=2,TARGET_CHECK_RAID=1,REACT_PASSIVE=0,CHARM_TYPE_POSSESS=1;
struct SpellInfo{uint32 attrs=0x10010000;bool HasAttribute(uint32 bit)const{return attrs&bit;}bool CanBeUsedInCombat()const;bool HasEffect(int effect)const{return effect==113;}};
struct Player;struct GroupReference{GroupReference* next(){return nullptr;}Player* GetSource(){return nullptr;}};struct Group{GroupReference* GetFirstMember(){return nullptr;}};
struct InstanceScript{bool encounter=false;bool IsEncounterInProgress(){return encounter;}};
struct Map{bool dungeon=false;bool IsDungeon(){return dungeon;}};
struct Player{bool combat=false,totem=false,guardian=false,controllable=false,assist=true,raid=true;uint32 level=80;Map map;InstanceScript instance;Group group;bool IsInCombat(){return combat;}bool IsPlayer(){return true;}Player* ToPlayer(){return this;}Map* GetMap(){return &map;}InstanceScript* GetInstanceScript(){return &instance;}Group* GetGroup(){return &group;}bool IsInMap(Player*){return true;}Player* GetVictim(){return nullptr;}float GetDistance(Player*){return 0;}float GetVisibilityRange(){return 90;}void EngageWithTarget(Player*){}bool IsTotem(){return totem;}bool IsGuardian(){return guardian;}bool IsControllableGuardian(){return controllable;}bool _IsValidAssistTarget(Player* p,SpellInfo const*){return p->assist;}bool IsInRaidWith(Player* p){return p->raid;}uint32 GetLevel(){return level;}};using Unit=Player;
struct Spell{Player* m_caster;SpellInfo const* m_spellInfo;int Check(bool reqCombat=true){auto traceStanceCast=[](int result,int){return result;};
@COMBAT@
return 0;}};
bool Raid(Player* _caster,Player* _referer,Player* unitTarget,SpellInfo const* _spellInfo){switch(TARGET_CHECK_RAID){@RAID@default:break;}return true;}
@CANCOMBAT@
struct Minion{bool inWorld=true,alive=true,charmed=false;int unSummons=0,init=0,removes=0,updates=0;uint32 duration=0;void InitStats(uint32 t){duration=t;}void InitSummon(){++init;}void Update(uint32){++updates;}void RemoveFromWorld(){inWorld=false;++removes;}};
struct Puppet:Minion{Player* owner;uint32 level=0;int react=-1;Player* GetOwner(){return owner;}void SetLevel(uint32 l){level=l;}void SetReactState(int r){react=r;}bool SetCharmedBy(Player* p,int type){assert(p==owner&&type==1);charmed=true;return true;}void RemoveCharmedBy(Player*){charmed=false;}bool IsInWorld(){return inWorld;}bool IsAlive(){return alive;}void UnSummon(){++unSummons;}void InitStats(uint32);void InitSummon();void Update(uint32);void RemoveFromWorld();};
@InitStats@
@InitSummon@
@Update@
@RemoveFromWorld@
struct CreatureTemplate{uint32 expansion=0;float ModHealth=.33f;};
struct CreatureBaseStats{float BaseHealth[3]{4274,7373,12600};@HEALTH@};
int main(){for(uint32 attrs:{@ATTRS@}){SpellInfo info{attrs};Player caster;Spell spell{&caster,&info};assert(spell.Check()==0);caster.combat=true;assert(spell.Check()==1);caster.combat=false;caster.map.dungeon=true;caster.instance.encounter=true;assert(spell.Check()==2);caster.instance.encounter=false;assert(spell.Check()==0);caster.combat=true;assert(spell.Check(false)==0);}
 Player caster,target;SpellInfo info;assert(Raid(&caster,&caster,&target,&info));target.raid=false;assert(!Raid(&caster,&caster,&target,&info));target.raid=true;target.assist=false;assert(!Raid(&caster,&caster,&target,&info));target.assist=true;target.totem=true;assert(!Raid(&caster,&caster,&target,&info));target.totem=false;target.guardian=true;assert(!Raid(&caster,&caster,&target,&info));target.controllable=true;assert(Raid(&caster,&caster,&target,&info));
 for(uint32 level:{1u,80u}){Player owner;owner.level=level;Puppet eye;eye.owner=&owner;eye.InitStats(45000);assert(eye.level==level&&eye.react==0&&eye.duration==45000);eye.InitSummon();assert(eye.charmed&&eye.init==1);eye.Update(1);assert(!eye.unSummons);eye.alive=false;eye.Update(1);assert(eye.unSummons==1);eye.RemoveFromWorld();assert(!eye.charmed&&!eye.inWorld&&eye.removes==1);eye.RemoveFromWorld();assert(eye.removes==1);}
 CreatureTemplate eye;CreatureBaseStats stats;assert(stats.GenerateHealth(&eye)==1411);eye.ModHealth=1;assert(stats.GenerateHealth(&eye)==4274);
}
