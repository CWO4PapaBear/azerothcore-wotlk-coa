#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <set>
#include <vector>
#include <map>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;
constexpr unsigned CLASS_HERO=10,VICTORY_RUSH=34428,VictoryRushHeal=965439,SPELL_VICTORIOUS=32216;
constexpr int HEAL=0,SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1;
constexpr std::array<unsigned,3>VictoryRushSpells={34428,634428,1134428};
bool Area52Enabled=true;
constexpr unsigned SKILL_LINE_ABILITY_LEARNED_ON_SKILL_VALUE=1,SKILL_LINE_ABILITY_LEARNED_ON_SKILL_LEARN=2,SPEC_MASK_ALL=3;
constexpr unsigned PROC_FLAG_KILLED=1,PROC_FLAG_KILL=2,PROC_FLAG_DEATH=0x1000000,PROC_ATTR_REQ_EXP_OR_HONOR=1,PROC_ATTR_REQ_MANA_COST=4;
struct SkillLineAbilityEntry {unsigned Spell,AcquireMethod,RaceMask,ClassMask,MinSkillLineRank,SupercededBySpell;};
SkillLineAbilityEntry reward;std::vector<SkillLineAbilityEntry const*>abilities;
struct Player;
struct SpellInfo {unsigned Id=34428,ManaCost=0,ManaCostPercentage=0;};
struct Unit {bool player=false,alive=true;unsigned maxHealth=1000,currentHealth=1;float healingTaken=1;
 virtual ~Unit()=default;virtual Player*ToPlayer(){return nullptr;}virtual Player const*ToPlayer()const{return nullptr;}
 bool honor=true;
 bool IsPlayer()const{return player;}bool IsAlive()const{return alive;}unsigned CountPctFromMaxHealth(int pct)const{return maxHealth*pct/100;}
 unsigned SpellHealingBonusDone(Unit*,SpellInfo const*,unsigned value,int,int){return value;}
 unsigned SpellHealingBonusTaken(Unit*,SpellInfo const*,unsigned value,int){return unsigned(value*healingTaken);}
 std::vector<unsigned>removed;void RemoveAurasDueToSpell(unsigned id){removed.push_back(id);}
};
struct Player:Unit {bool area=true;unsigned cl=10;std::set<unsigned>known;std::vector<int>percent;Unit*recipient=nullptr;
 Player(){player=true;}Player*ToPlayer()override{return this;}Player const*ToPlayer()const override{return this;}
 bool world=true;unsigned getRaceMask()const{return 1;}unsigned getClassMask()const{return 1u<<(cl-1);}
 bool IsInWorld()const{return world;}unsigned GetActiveSpec()const{return 0;}
 bool isHonorOrXPTarget(Unit*target)const{return target->honor;}
 std::vector<SkillLineAbilityEntry const*>GetSkillLineAbilitiesBySkillLine(unsigned skill){return skill==95?abilities:std::vector<SkillLineAbilityEntry const*>{};}
 void removeSpell(unsigned id,unsigned,bool){known.erase(id);}void addSpell(unsigned id,unsigned,bool,bool){known.insert(id);}void learnSpell(unsigned id,bool,bool){known.insert(id);}
 void learnSkillRewardedSpells(unsigned,unsigned);
 unsigned getClass()const{return cl;}bool HasSpell(unsigned id)const{return known.contains(id);}
 void CastCustomSpell(Unit*target,unsigned id,int const*amount,void*,void*,bool){assert(id==965439);recipient=target;percent.push_back(*amount);}
};
namespace AscensionFreePick {bool Applies(Player const*p){return p&&p->area;}}
struct Manager {std::map<unsigned,SpellInfo>info;std::multimap<unsigned,SkillLineAbilityEntry const*>links;
 unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}SpellInfo const*GetSpellInfo(unsigned id)const{auto i=info.find(id);return i==info.end()?nullptr:&i->second;}
 auto GetSkillLineAbilityMapBounds(unsigned id){return links.equal_range(id);}
}manager,*sSpellMgr=&manager;
@SKILL@

struct ProcEventInfo{Unit*actor=nullptr,*target=nullptr;unsigned flags=2;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}unsigned GetTypeMask()const{return flags;}SpellInfo const*GetSpellInfo(){return nullptr;}};
struct SpellProcEntry{unsigned ProcFlags=0,AttributesMask=0;};
SpellProcEntry generated(unsigned procFlags){SpellProcEntry procEntry;procEntry.ProcFlags=procFlags;
@GEN@
return procEntry;}
bool eligibleKill(SpellProcEntry const&procEntry,ProcEventInfo&eventInfo){
@KILL@
return false;}

struct Probe {Unit*caster=nullptr,*target=nullptr;SpellInfo info;
 Unit*GetCaster(){return caster;}Unit*GetTarget(){return caster;}Unit*GetHitUnit(){return target;}SpellInfo const*GetSpellInfo(){return &info;}
 @LOAD@
 @HEAL@
 @KNOWS@
 @CAST@
};
struct Spell {int effectHandleMode=1,damage=10,m_damage=0,m_damageBeforeTakenMods=0;Unit*unitTarget=nullptr,*m_originalCaster=nullptr;SpellInfo*m_spellInfo=nullptr;void EffectHealPct(SpellEffIndex);};
@PCT@
int main(){
 @REWARD@
 abilities={&reward};manager.info[32215]={32215};
 for (bool world:{false,true}){Player owner;owner.world=world;owner.learnSkillRewardedSpells(95,1);assert(owner.HasSpell(32215));owner.learnSkillRewardedSpells(95,1);assert(owner.known.size()==1);}
 {Player owner;owner.cl=3;owner.learnSkillRewardedSpells(95,1);assert(owner.known.empty());owner.cl=10;owner.learnSkillRewardedSpells(96,1);assert(owner.known.empty());}
 Player p;Unit npc;Player enemy;Probe probe;probe.caster=&p;probe.target=&npc;
 assert(!probe.Load());p.area=false;assert(probe.Load());p.area=true;probe.info.Id=403;assert(!probe.Load());probe.info.Id=34428;
 for (bool playerTarget:{false,true})for(unsigned maximum:{100u,101u,1000u,50000u}){
  probe.target=playerTarget?static_cast<Unit*>(&enemy):&npc;p.maxHealth=maximum;p.currentHealth=1;p.percent.clear();
  probe.Heal(0);assert(p.percent.size()==1&&p.percent[0]==(playerTarget?8:10)&&p.recipient==&p);
  Spell spell;spell.damage=p.percent[0];spell.unitTarget=&p;spell.m_originalCaster=&p;spell.m_spellInfo=&probe.info;spell.EffectHealPct(0);
  assert(-spell.m_damage==int(maximum*(playerTarget?8:10)/100));
  p.healingTaken=.8f;spell.m_damage=0;spell.m_damageBeforeTakenMods=0;spell.EffectHealPct(0);assert(-spell.m_damage==int(unsigned(maximum*(playerTarget?8:10)/100)*.8f));p.healingTaken=1;
  spell.effectHandleMode=0;spell.m_damage=0;spell.EffectHealPct(0);assert(!spell.m_damage);
  spell.effectHandleMode=1;p.alive=false;spell.EffectHealPct(0);assert(!spell.m_damage);p.alive=true;
 }
 p.percent.clear();Area52Enabled=false;probe.Heal(0);assert(p.percent.empty());Area52Enabled=true;
 p.cl=3;probe.Heal(0);assert(p.percent.empty());p.cl=10;probe.target=nullptr;probe.Heal(0);assert(p.percent.empty());
 ProcEventInfo event;event.actor=&p;event.target=&npc;auto kill=generated(PROC_FLAG_KILL);assert(kill.AttributesMask&PROC_ATTR_REQ_EXP_OR_HONOR);assert(eligibleKill(kill,event));npc.honor=false;assert(!eligibleKill(kill,event));npc.honor=true;event.flags=0;assert(!eligibleKill(kill,event));event.flags=PROC_FLAG_KILL;
 assert(!probe.KnowsVictoryRush(event));for(auto id:VictoryRushSpells){p.known={id};assert(probe.KnowsVictoryRush(event));}
 p.removed.clear();probe.HandleCast();assert((p.removed==std::vector<unsigned>{32216,965664}));
 p.area=false;p.removed.clear();probe.HandleCast();assert((p.removed==std::vector<unsigned>{32216}));
 probe.caster=nullptr;probe.HandleCast();
}
