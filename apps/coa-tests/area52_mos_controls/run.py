from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
w=(root/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text();leap=w[w.index('class spell_area52_demonic_leap'):];move=w[w.index('class movement_area52_demonic_leap'):]
d=(root/'src/server/scripts/Spells/spell_dk.cpp').read_text();grip=d[d.index('class spell_dk_death_grip'):];raiseally=d[d.index('class spell_dk_raise_ally'):]
s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();vortex=s[s.index('class aura_ascension_ursols_vortex_range'):];mass=s[s.index('class Area52MassEntanglement'):]
b=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();blood=b[b.index('class spell_sha_bloodlust'):]
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <list>
#include <set>
#include <vector>
#include "AscensionSummonedEffects.h"
#include "AscensionWhiteWalkerSupportRules.h"
using uint32=unsigned;using SpellEffIndex=unsigned;using SpellCastResult=int;using MovementInfo=int;using AuraRemoveMode=int;
constexpr unsigned TRIGGERED_FULL_MASK=1,MSG_MOVE_FALL_LAND=1,MSG_MOVE_START_SWIM=2,UNIT_STATE_JUMPING=1,MOVEMENTFLAG_FALLING=1,SPELL_SHAMAN_SATED=57724,SPELL_SHAMAN_EXHAUSTION=57723;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_TOO_CLOSE=1,SPELL_FAILED_MOVING=2,SPELL_FAILED_BAD_TARGETS=3,SPELL_FAILED_TARGET_NOT_DEAD=4,AURA_REMOVE_BY_EXPIRE=1,AURA_REMOVE_BY_ENEMY_SPELL=2;
bool Area52Enabled=true;
struct Unit{bool player=true,active=true,alive=true,jump=false,fall=false;float x=0;unsigned guid=1,cooldowns=0,castId=0,casts=0;Unit*castTarget=nullptr;std::set<unsigned>auras;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}bool IsAlive(){return alive;}bool HasAura(unsigned id){return auras.contains(id);}void RemoveAurasDueToSpell(unsigned id){auras.erase(id);}void RemoveSpellCooldown(unsigned id,bool){assert(id==954521);++cooldowns;}unsigned GetGUID(){return guid;}template<class...T>void CastSpell(Unit*t,unsigned id,T...){castTarget=t;castId=id;++casts;}bool HasUnitState(unsigned){return jump;}bool HasUnitMovementFlag(unsigned){return fall;}float GetExactDist(Unit*u){return std::abs(x-u->x);}bool IsWithinDist(Unit*u,float r){return GetExactDist(u)<=r;}};using Player=Unit;using Creature=Unit;using WorldObject=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}
namespace Area52MysticRealm{bool UsesFreePickEngine(){return Area52Enabled;}}
struct AuraEffect{};struct Aura{unsigned id=954507;Unit*caster;unsigned GetId(){return id;}Unit*GetCaster(){return caster;}};struct AuraApplication{Aura*a;Aura*GetBase(){return a;}};
namespace Acore{struct UnitAuraCheck{bool present;unsigned id;bool operator()(Unit*u){return u->HasAura(id)==present;}};}
struct Leap{Unit*u;bool _reactivated=false;static constexpr unsigned WingsVisual=954543;Unit*GetCaster(){return u;}@BEFORE@ @AFTER@ @VISUAL@};struct Move{@MOVE@};
struct Grip{Unit*caster,*target;Unit*GetCaster(){return caster;}Unit*GetExplTargetUnit(){return target;}@GRIP@};struct Raise{Unit*target;Unit*GetExplTargetUnit(){return target;}@RAISE@};
struct Mass{@MASS@};struct Blood{Unit*target;Unit*GetHitUnit(){return target;}@FILTER@ @DEBUFF@};
using namespace AscensionSummonedEffects;Creature*anchor=nullptr;Creature*OwnedCreature(Unit*,unsigned id,float radius){assert(id==840034&&radius==60);return anchor;}
struct Vortex{Unit*owner,*target;unsigned removed=0,id=954505;unsigned GetId(){return id;}Unit*GetCaster(){return owner;}Unit*GetTarget(){return target;}void Remove(){++removed;}@VORTEX@};
int main(){
for(bool active:{false,true})for(unsigned opcode:{0u,1u,2u}){Area52Enabled=active;Player p;p.auras={954543};Move m;m.OnPlayerMove(&p,0,opcode);assert(p.HasAura(954543)==!(active&&opcode));}
for(bool reactivated:{false,true}){Unit p;if(reactivated)p.auras.insert(954521);Leap l{&p};l.Before();l.Visual(2);l.After();assert(p.cooldowns==unsigned(!reactivated)&&p.castId==954543&&p.castTarget==&p);}
Unit caster,target;Grip g{&caster,&target};for(bool player:{false,true})for(float distance:{7.9f,8.0f,20.0f}){target.player=player;target.x=distance;caster.jump=caster.fall=false;assert(g.CheckCast()==(player&&distance<8?1:0));caster.jump=true;assert(g.CheckCast()==(player&&distance<8?1:2));caster.jump=false;caster.fall=true;assert(g.CheckCast()==(player&&distance<8?1:2));}Raise r{nullptr};assert(r.CheckCast()==3);r.target=&target;target.alive=true;assert(r.CheckCast()==4);target.alive=false;assert(r.CheckCast()==0);
for(int mode:{0,1,2,3,4})for(bool alive:{false,true})for(bool active:{false,true}){caster.active=active;caster.casts=0;target.alive=alive;Aura a{954507,&caster};AuraApplication ap{&a};Mass m;m.OnAuraRemove(&target,&ap,mode);bool expected=alive&&active&&(mode==1||mode==2);assert(caster.casts==unsigned(expected));if(expected)assert(caster.castId==954499&&caster.castTarget==&target);a.id=1;caster.casts=0;m.OnAuraRemove(&target,&ap,mode);assert(!caster.casts);}
Unit normal,sated,exhausted;sated.auras={57724};exhausted.auras={57723};std::list<Unit*>targets={&normal,&sated,&exhausted};Blood blood{&normal};blood.RemoveInvalidTargets(targets);assert(targets.size()==1&&targets.front()==&normal);blood.ApplyDebuff();assert(normal.castId==57724&&normal.castTarget==&normal);blood.target=nullptr;blood.ApplyDebuff();
Area52Enabled=true;Unit owner,t,v;owner.guid=77;anchor=&v;Vortex probe{&owner,&t};t.x=4;probe.Check(nullptr);assert(!probe.removed&&!v.casts);t.x=6;probe.Check(nullptr);assert(probe.removed==1&&v.castId==954506&&v.castTarget==&t);probe.removed=0;v.casts=0;t.auras={954506};probe.Check(nullptr);assert(!probe.removed&&!v.casts);t.auras.clear();anchor=nullptr;probe.Check(nullptr);assert(!probe.removed);probe.owner=nullptr;probe.Check(nullptr);assert(!probe.removed);probe.owner=&owner;probe.id=1;anchor=&v;probe.Check(nullptr);assert(!probe.removed);
}
"""
for key,val in [('BEFORE',method(leap,'void Before()')),('AFTER',method(leap,'void After()')),('VISUAL',method(leap,'void Visual(')),('MOVE',method(move,'void OnPlayerMove(')),('GRIP',method(grip,'SpellCastResult CheckCast()')),('RAISE',method(raiseally,'SpellCastResult CheckCast()')),('MASS',method(mass,'void OnAuraRemove(')),('FILTER',method(blood,'void RemoveInvalidTargets(')),('DEBUFF',method(blood,'void ApplyDebuff()')),('VORTEX',method(vortex,'void Check('))]:code=code.replace('@'+key+'@',val.replace(' override',''))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual DemonicLeap first/second cast cooldown+landing/swim visuals; DeathGrip8yardPvP/movement cast checks; RaiseAlly null/dead checks; MassEntanglement expiry/dispel-only live-target explosion and wrongmode/realm/dead guards; Bloodlust sated/exhaustion filtering; Vortex radius/ownedanchor/singlepull guards. Engine motion/hit resolution, raisedghoul creation, guardianAI and proc delivery are separate gates.')
