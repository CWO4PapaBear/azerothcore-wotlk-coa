from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
native=block(s,'void AuraEffect::HandlePeriodicManaLeechAuraTick(')
code=r'''#include <algorithm>
#include <cassert>
#include <cstdint>
#include <string>
using int32=int;using Powers=int;
#define LOG_DEBUG(...)
constexpr int POWER_MANA=0,SPELL_EFFECT_PERSISTENT_AREA_AURA=27,SPELL_MISS_NONE=0,AURA_INTERRUPT_FLAG_TAKE_DAMAGE=1,SPELLFAMILY_WARLOCK=5;
struct Unit;struct AuraEffect;
template<class T,class P>int CalculatePct(T a,P p){return int(a*p/100);}
template<class T,class P>void ApplyPct(T&a,P p){a=CalculatePct(a,p);}
struct Effect{int Effect=6;float CalcValueMultiplier(Unit*)const{return 1;}};
struct Info{struct Effect Effects[3];int ManaCostPercentage=3,SpellFamilyName=9;unsigned SpellFamilyFlags[3]{};int GetSchoolMask()const{return 8;}};
struct Guid{std::string ToString()const{return {};}};
struct SpellPeriodicAuraLogInfo{template<class...T>SpellPeriodicAuraLogInfo(T...){}};
struct Unit{int maximum=10000,power=5000;bool alive=true,immune=false;int logs=0;bool IsAlive(){return alive;}bool CanLosePowerToSpell(int){return true;}bool IsImmunedToAuraPeriodicTick(Unit*,Info const*){return immune;}int SpellHitResult(Unit*,Info const*,bool){return 0;}int GetMaxPower(int){return maximum;}Guid GetGUID(){return {};}int GetSpellCritDamageReduction(int){return 0;}int ModifyPower(int,int delta){int old=power;power=std::clamp(power+delta,0,maximum);return power-old;}void SendPeriodicAuraLog(SpellPeriodicAuraLogInfo*){++logs;}void AddThreat(Unit*,float,int,Info const*){}void RemoveAurasWithInterruptFlags(int){}template<class...T>void CastCustomSpell(T...){} };
namespace LocalLevelScaling{float PoolThreatFor(Unit*,Unit*,float x){return x;}}
struct Base{AuraEffect const*GetEffect(int)const{return nullptr;}};
struct AuraEffect{int m_amount=1;Info info;Info const*m_spellInfo=&info;Base base;int GetMiscValue()const{return 0;}Info const*GetSpellInfo()const{return m_spellInfo;}int GetEffIndex()const{return 0;}Guid GetCasterGUID()const{return {};}int GetId()const{return 3034;}int GetAmount()const{return m_amount;}Base const*GetBase()const{return &base;}void SendTickImmune(Unit*,Unit*)const{}void HandlePeriodicManaLeechAuraTick(Unit*,Unit*)const;};
@NATIVE@
int main(){AuraEffect aura;Unit caster,target;caster.power=0;aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(target.power==4900&&caster.power==100&&target.logs==1);aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(target.power==4800&&caster.power==200);target.power=30;aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(target.power==0&&caster.power==230);target.immune=true;aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(caster.power==230);target.immune=false;target.maximum=100000;target.power=10000;caster.maximum=1000;caster.power=0;aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(target.power==9980&&caster.power==20);aura.info.ManaCostPercentage=0;target.power=100;caster.power=0;aura.HandlePeriodicManaLeechAuraTick(&target,&caster);assert(target.power==99&&caster.power==1);}
'''.replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact native periodic mana-leech handler: drain, matching energize, repeat ticks, remaining-mana cap, caster-mana cap, immunity and flat/percentage modes. Bounded Unit adapter; no live gameplay or assertion of client rendering.')
