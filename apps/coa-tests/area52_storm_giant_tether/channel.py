from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
t=(R/'src/server/coa/AscensionTaming.cpp').read_text()
a=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
code=r'''
#include <cassert>
#include <cstdint>
#include <list>
#include <cstdio>
using uint32=std::uint32_t;using int32=std::int32_t;
struct Player;struct Creature;
struct Unit{bool area=true,alive=true,threat=true,player=false;Unit* victim=nullptr;int threats=0;virtual ~Unit()=default;Player const* ToPlayer()const;Creature* ToCreature();bool IsAlive()const{return alive;}Unit* GetVictim()const{return victim;}bool CanHaveThreatList(){return threat;}void AddThreat(Unit*,float amount){assert(amount==10.0f);++threats;}};
struct Player:Unit{Player(){player=true;}};
struct AI{Unit* owner;int attacks=0;void AttackStart(Unit* c){owner->victim=c;++attacks;}};
struct Creature:Unit{bool IsAIEnabled=true;struct AI ai{this};struct AI* AI(){return &ai;}};
Player const* Unit::ToPlayer()const{return player?static_cast<Player const*>(this):nullptr;}
Creature* Unit::ToCreature(){return player?nullptr:static_cast<Creature*>(this);}
namespace AscensionFreePick{bool Applies(Player const* p){return p&&p->area;}}
namespace AscensionTaming{
@IS@
@ATTENTION@
@PERIOD@
@BEGIN@
}
struct AuraApplication{bool HasEffect(int){return true;}} application;
struct Base{int duration=20000;int GetDuration(){return duration;}bool IsPassive(){return false;}bool IsPermanent(){return false;}};
struct AuraEffect{Base base;bool m_isPeriodic=true;uint32 m_tickNumber=0,m_amplitude=20000;int32 m_periodicTimer=20000;int ticks=0;Base* GetBase(){return &base;}uint32 GetTotalTicks(){return 20000/m_amplitude;}void UpdatePeriodic(Unit*){}void GetApplicationList(std::list<AuraApplication*>& list){list.push_back(&application);}int GetEffIndex(){return 1;}void PeriodicTick(AuraApplication*,Unit*){++ticks;}void Update(uint32,Unit*);};
@UPDATE@
int main(){using namespace AscensionTaming;Player p;Creature target;Unit other;
 for(uint32 id:{891u,899u,91606u,93569u}){
  target.victim=nullptr;target.threats=0;target.ai.attacks=0;
  assert(IsArea52Domination(&p,id));assert(!HasDominationAttention(&p,&target,id));
  BeginDomination(&p,&target,id);assert(target.victim==&p&&target.threats==1&&target.ai.attacks==1);
  assert(HasDominationAttention(&p,&target,id));target.victim=&other;assert(!HasDominationAttention(&p,&target,id));
  BeginDomination(&p,&target,id);assert(target.victim==&other&&target.ai.attacks==1);
  target.victim=&p;target.alive=false;assert(!HasDominationAttention(&p,&target,id));target.alive=true;
  assert(!HasDominationAttention(&p,nullptr,id));assert(DominationPeriod(&p,id,1,18000)==20000);assert(DominationPeriod(&p,id,0,18000)==18000);
  AuraEffect effect;effect.m_amplitude=DominationPeriod(&p,id,1,18000);effect.m_periodicTimer=effect.m_amplitude;
  effect.base.duration=2000;effect.Update(18000,&p);assert(effect.ticks==0);
  effect.base.duration=1;effect.Update(1999,&p);assert(effect.ticks==0);
  effect.base.duration=0;effect.Update(1,&p);assert(effect.ticks==1);effect.Update(20000,&p);assert(effect.ticks==1);
  p.area=false;assert(DominationPeriod(&p,id,1,18000)==18000);assert(HasDominationAttention(&p,nullptr,id));p.area=true;
 }
 assert(DominationPeriod(&p,1515,1,18000)==18000);assert(HasDominationAttention(&p,nullptr,1515));
 puts("PASS native undead/elemental channel contracts and periodic Update: 891/899/91606/93569, full20sec and one completion, initial attention, aggro loss/death, no forced taunt of another victim, other modes/spells isolated.");
}
'''
for tag,mark in [('IS','bool IsArea52Domination('),('ATTENTION','bool HasDominationAttention('),('PERIOD','std::uint32_t DominationPeriod('),('BEGIN','void BeginDomination(')]:code=code.replace('@'+tag+'@',block(t,mark))
code=code.replace('@UPDATE@',block(a,'void AuraEffect::Update('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
