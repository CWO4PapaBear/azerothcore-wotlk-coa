from pathlib import Path
import subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('void AuraEffect::HandleObsModPowerAuraTick(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
func=s[a:b]
def rows(name):
 raw=Path('/data/dbc',name+'.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);return {r[0]:r for i in range(n) if (r:=struct.unpack_from('<'+str(z//4)+'I',raw,20+i*z))}
r=rows('Spell')[12051];assert r[95]==21 and r[110]==0;duration=rows('SpellDuration')[r[40]][1];ticks=duration//r[98];amount=r[80]+1;assert ticks>0
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
using int32=int32_t;using int64=int64_t;using uint32=uint32_t;using Powers=int;
constexpr int POWER_MANA=0,POWER_ALL=-1;
#define LOG_DEBUG(...)
struct Info{};struct Threat{float value=0;template<class...T>void ForwardThreatForAssistingMe(void*,float v,T...){value+=v;}};
struct Unit{bool player=true,alive=true,immune=false;int power=0,max=10000,logs=0;Threat threat;Unit* ToPlayer(){return player?this:nullptr;}bool IsAlive(){return alive;}int getPowerType(){return 0;}int GetMaxPower(int){return max;}int GetPower(int){return power;}bool IsImmunedToAuraPeriodicTick(Unit*,Info const*){return immune;}template<class T>void SendPeriodicAuraLog(T*){++logs;}int ModifyPower(int,int delta){int old=power;power=std::clamp(power+delta,0,max);return power-old;}bool GainsManaWithoutThreat(){return false;}Threat& GetThreatMgr(){return threat;}};using Player=Unit;
struct Scripts{bool allowed=true;bool OnPlayerCanRegenerate(Unit*,int32){return allowed;}}scripts;auto*sScriptMgr=&scripts;
struct Base{bool permanent=false;bool IsPermanent()const{return permanent;}};
struct AuraEffect{int m_amount=@AMOUNT@;Info info;Base base;uint32 GetId()const{return 12051;}int GetMiscValue()const{return 0;}Info const* GetSpellInfo()const{return &info;}void SendTickImmune(Unit*,Unit*)const{}Base const* GetBase()const{return &base;}void HandleObsModPowerAuraTick(Unit*,Unit*)const;};
struct SpellPeriodicAuraLogInfo{template<class...T>SpellPeriodicAuraLogInfo(T...){}};
@FUNC@
int main(){Unit caster,target;AuraEffect effect;for(int i=0;i<@TICKS@;++i)effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==std::min(target.max,@TICKS@*@AMOUNT@*target.max/100));assert(target.threat.value==target.power*.5f);
 target.power=9950;target.threat.value=0;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==10000&&target.threat.value==25);
 target.power=0;target.alive=false;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);target.alive=true;target.immune=true;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);target.immune=false;
 scripts.allowed=false;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);scripts.allowed=true;effect.m_amount=-10;effect.HandleObsModPowerAuraTick(&target,&caster);assert(target.power==0);
}
'''.replace('@AMOUNT@',str(amount)).replace('@TICKS@',str(ticks)).replace('@FUNC@',func)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print(f'PASS native Evocation mana handler: DBC{amount}% per tick/{ticks}ticks/{duration}ms, cap/actualgain threat/dead/immune/regen-disabled/negative controls. Channel movement/interruption and stun-immunity aura lifecycle separate.')
