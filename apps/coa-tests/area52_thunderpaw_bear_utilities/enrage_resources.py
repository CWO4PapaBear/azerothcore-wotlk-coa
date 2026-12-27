from pathlib import Path
import subprocess,tempfile,json,struct
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
r=json.loads((here/'records.json').read_text())['5229']['fields'];assert r[95]==24 and r[110]==1 and r[80]+r[74]==10 and r[71:73]==[6,30] and r[81]+r[75]==200
b=(here/'SpellDuration.dbc').read_bytes();_,n,f,w,z=struct.unpack_from('<4s4I',b);duration=next(struct.unpack_from('<'+str(f)+'I',b,20+i*w)[1]for i in range(n)if struct.unpack_from('<I',b,20+i*w)[0]==r[40]);assert duration==10000 and r[98]==1000

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
a=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
code=r'''
#include <algorithm>
#include <cassert>
#include <initializer_list>
using int32=int;using uint32=unsigned;using Powers=unsigned;constexpr unsigned POWER_MANA=0,POWER_RAGE=1,CLASS_WITCH_HUNTER=100,CLASS_WILDWALKER=101,CLASS_NECROMANCER=102,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1;
#define LOG_DEBUG(...) ((void)0)
struct AuraEffect;struct Info{bool bypass=false;bool HasAttribute(unsigned)const{return bypass;}};
struct SpellPeriodicAuraLogInfo{SpellPeriodicAuraLogInfo(AuraEffect const*,int,int,int,int,float,bool){}};
struct Threat{unsigned calls=0;float amount=0;void ForwardThreatForAssistingMe(void*,float n,Info const*,bool){++calls;amount=n;}};
struct Unit{bool player=true,alive=true,immune=false;unsigned klass=0,active=1,maximum=1000,modify=0,logs=0;int power=0;Threat threat{};bool IsPlayer()const{return player;}unsigned getClass()const{return klass;}bool HasActivePowerType(unsigned p)const{return p==active;}bool HasNecromancerManaPool(Powers)const;bool CanReceivePowerFromSpell(Powers);bool IsAlive(){return alive;}unsigned GetMaxPower(unsigned){return maximum;}bool IsImmunedToAuraPeriodicTick(Unit*,Info const*){return immune;}unsigned GetPower(unsigned){return power;}void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*){++logs;}int ModifyPower(unsigned p,int n){assert(p==1);++modify;int before=power;power=std::clamp(power+n,0,int(maximum));return power-before;}bool GainsManaWithoutThreat(){return false;}Threat&GetThreatMgr(){return threat;}};
@RECEIVE@
@NECRO@
struct Aura{bool permanent=false;bool IsPermanent(){return permanent;}};
struct AuraEffect{Info info{};Info const*m_spellInfo=&info;int m_amount=10;Aura aura{};mutable unsigned immunes=0;int GetMiscValue()const{return 1;}Info const*GetSpellInfo()const{return &info;}Aura*GetBase()const{return const_cast<Aura*>(&aura);}void SendTickImmune(Unit*,Unit*)const{++immunes;}void HandlePeriodicEnergizeAuraTick(Unit*,Unit*)const;};
@TICK@
int main(){AuraEffect effect;Unit owner;for(unsigned i=0;i<@TICKS@;++i)effect.HandlePeriodicEnergizeAuraTick(&owner,&owner);assert(owner.power==100&&owner.modify==10&&owner.logs==10&&owner.threat.amount==5);for(unsigned guard:{0u,1u,2u,3u}){Unit target;target.alive=guard!=0;target.maximum=guard==1?0:1000;target.immune=guard==2;target.active=guard==3?3:1;effect.HandlePeriodicEnergizeAuraTick(&target,&owner);assert(!target.modify&&!target.logs);}Unit capped;capped.power=1000;effect.aura.permanent=true;effect.HandlePeriodicEnergizeAuraTick(&capped,&owner);assert(!capped.logs);effect.aura.permanent=false;effect.HandlePeriodicEnergizeAuraTick(&capped,&owner);assert(capped.logs==1&&capped.power==1000&&capped.threat.amount==0);effect.m_amount=-10;Unit negative;effect.HandlePeriodicEnergizeAuraTick(&negative,&owner);assert(!negative.power);effect.m_amount=10;Unit nullcaster;effect.HandlePeriodicEnergizeAuraTick(&nullcaster,nullptr);assert(nullcaster.power==10&&!nullcaster.threat.calls);Unit secondary;secondary.active=3;secondary.klass=CLASS_WILDWALKER;effect.HandlePeriodicEnergizeAuraTick(&secondary,&owner);assert(secondary.power==10);Unit wrong;wrong.active=3;effect.HandlePeriodicEnergizeAuraTick(&wrong,&owner);assert(!wrong.power);}
'''.replace('@TICKS@',str(duration//r[98])).replace('@RECEIVE@',block(u,'bool Unit::CanReceivePowerFromSpell(')).replace('@NECRO@',block(u,'bool Unit::HasNecromancerManaPool(')).replace('@TICK@',block(a,'void AuraEffect::HandlePeriodicEnergizeAuraTick('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete actual periodicEnrage energize consumer+nativeCanReceivePowerFromSpell: actual10units(1rage)/1000ms for10000ms10ticks, alive/powerpool/activepower/immunity/negative/cap/permanent/nullcaster andsecondarypool policies, threat fromresolvedgain. Tick scheduling isactualdata-count adapter; UnitModifyPower clamp/Worldpacket delivery are explicit APIs withnativepoolfixture separate; direct200units payload coveredtalentresource.')
