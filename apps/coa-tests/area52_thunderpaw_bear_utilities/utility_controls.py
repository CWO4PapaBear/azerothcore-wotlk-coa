from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();t=(root/'src/server/game/Combat/ThreatManager.cpp').read_text()
code=r'''
#include <cassert>
#include <vector>
#include <map>
#include <unordered_map>
#include <cstdint>
using uint32=unsigned;using uint8=uint8_t;using ObjectGuid=unsigned;
constexpr unsigned AURA_EFFECT_HANDLE_REAL=1,SPELL_AURA_MOD_TAUNT=11,UNIT_STATE_STUNNED=1,THREAT_UPDATE_INTERVAL=1000;
struct Unit;struct AuraEffect;
struct ThreatReference{enum TauntState{TAUNT_STATE_NONE=0,TAUNT_STATE_TAUNT=1};unsigned state=0,updates=0;void UpdateTauntState(TauntState n=TAUNT_STATE_NONE){state=n;++updates;}};
struct ThreatManager{Unit*_owner;std::map<unsigned,ThreatReference*>_myThreatListEntries{};unsigned evaluations=0,reselects=0,_updateTimer=0;void EvaluateSuppressed(bool =false){++evaluations;}void UpdateVictim(){++reselects;}void TauntUpdate();};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;AuraEffectList auras;bool alive=true,threat=true,stunned=false;unsigned controlled=0;ThreatManager manager{this};bool IsAlive(){return alive;}bool CanHaveThreatList(){return threat;}ThreatManager&GetThreatMgr(){return manager;}AuraEffectList const&GetAuraEffectsByType(unsigned){return auras;}void SetControlled(bool apply,unsigned state){assert(state==1);stunned=apply;++controlled;}};
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};
struct AuraEffect{unsigned caster=1;unsigned GetCasterGUID()const{return caster;}void HandleModTaunt(AuraApplication const*,uint8,bool)const;void HandleAuraModStun(AuraApplication const*,uint8,bool)const;};
@TAUNT@
@STUN@
@UPDATE@
int main(){Unit target;AuraApplication app{&target};AuraEffect first{1},second{2},foreign{3};ThreatReference one,two;target.manager._myThreatListEntries={{1,&one},{2,&two}};target.auras={&first};first.HandleModTaunt(&app,0,true);assert(!target.manager.reselects);first.HandleModTaunt(&app,1,true);assert(one.state==1&&two.state==0&&target.manager.reselects==1&&target.manager._updateTimer==1000);target.auras.push_back(&second);second.HandleModTaunt(&app,1,true);assert(one.state==1&&two.state==2);target.auras={&first};second.HandleModTaunt(&app,1,false);assert(one.state==1&&two.state==0);target.auras.clear();first.HandleModTaunt(&app,1,false);assert(one.state==0&&two.state==0);target.auras={&foreign};foreign.HandleModTaunt(&app,1,true);assert(one.state==0&&two.state==0);auto n=target.manager.reselects;target.alive=false;first.HandleModTaunt(&app,1,true);assert(target.manager.reselects==n);target.alive=true;target.threat=false;first.HandleModTaunt(&app,1,true);assert(target.manager.reselects==n);first.HandleAuraModStun(&app,0,true);assert(!target.controlled);first.HandleAuraModStun(&app,1,true);assert(target.stunned&&target.controlled==1);first.HandleAuraModStun(&app,1,false);assert(!target.stunned&&target.controlled==2);}
'''.replace('@TAUNT@',block(a,'void AuraEffect::HandleModTaunt(')).replace('@STUN@',block(a,'void AuraEffect::HandleAuraModStun(')).replace('@UPDATE@',block(t,'void ThreatManager::TauntUpdate('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native ChallengingRoar/Growl aura11->ThreatManager::TauntUpdate ownership/latestpriority/remove/foreign/noThreatList/dead/mode and immediatevictimreselectiondispatch; Bashstun12 applies/removescontrolledstate andsuppression. Actual threatreference/victimselector/statemovement are adapters; area/range/immunity admission source/data gates separate.')

