from pathlib import Path
import subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectInterruptCast(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
func=s[a:b]
def dbc(name):
 raw=Path('/data/dbc',name+'.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);return {r[0]:r for i in range(n) if (r:=struct.unpack_from('<'+str(z//4)+'I',raw,20+i*z))}
r=dbc('Spell')[2139];duration=dbc('SpellDuration')[r[40]][1];assert r[71]==68
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;using CurrentSpellTypes=int;
constexpr int SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,CURRENT_FIRST_NON_MELEE_SPELL=0,CURRENT_GENERIC_SPELL=0,CURRENT_CHANNELED_SPELL=1,CURRENT_AUTOREPEAT_SPELL=2,SPELL_STATE_CASTING=1,SPELL_STATE_PREPARING=2,SPELL_PREVENTION_TYPE_SILENCE=1,SPELL_INTERRUPT_FLAG_INTERRUPT=1,CHANNEL_INTERRUPT_FLAG_INTERRUPT=1,SPELLVALUE_BASE_POINT2=2;
struct Info{uint32 Id=2139,PreventionType=1,InterruptFlags=1,ChannelInterruptFlags=1;uint32 GetSchoolMask()const{return 64;}};
using SpellInfo=Info;
struct Spell;struct Unit{bool alive=true,player=true,active=false;int locks=0,lastDuration=0,interrupts=0;uint32 school=0;Spell* current[2]={};bool IsAlive(){return alive;}bool IsPlayer(){return player;}Unit* ToPlayer(){return player?this:nullptr;}Spell* GetCurrentSpell(int i){return current[i];}int32 CalcSpellDuration(Info const*){return @DURATION@;}int32 ModSpellDuration(Info const*,Unit*,int32 d,bool,int){return d;}void ProhibitSpellSchool(uint32 s,uint32 d){++locks;school=s;lastDuration=d;}void InterruptSpell(int i,bool){++interrupts;current[i]=nullptr;}bool HasAura(uint32){return false;}bool IsFriendlyTo(Unit*){return false;}void CastSpell(Unit*,uint32,bool){}void CastCustomSpell(uint32,int,int,Unit*,bool){}};
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->active;}}
struct Scripts{int success=0,adjust=0;void OnSpellInterruptDuration(Spell*,Unit*,int32& d){d+=adjust;}void OnSpellSuccessfulInterrupt(Spell*,Unit*){++success;}}scripts;auto*sScriptMgr=&scripts;
struct Spell{int effectHandleMode=1,state=SPELL_STATE_PREPARING,castTime=2000;bool canInterrupt=true;Unit* unitTarget=nullptr;Unit* m_caster=nullptr;Unit* m_originalCaster=nullptr;Info* m_spellInfo;int getState(){return state;}int GetCastTime(){return castTime;}bool IsInterruptable(){return canInterrupt;}void ExecuteLogEffectInterruptCast(int,Unit*,uint32){}void EffectInterruptCast(int);};
@FUNC@
int main(){Unit caster,target;Info info,victimInfo;Spell current;current.m_spellInfo=&victimInfo;Spell counter;counter.m_caster=&caster;counter.m_originalCaster=&caster;counter.unitTarget=&target;counter.m_spellInfo=&info;
 for(int slot=0;slot<2;++slot){target.current[slot]=&current;counter.EffectInterruptCast(0);assert(target.interrupts==slot+1&&target.lastDuration==@DURATION@&&target.school==64&&scripts.success==slot+1);}
 target.current[0]=&current;current.canInterrupt=false;counter.EffectInterruptCast(0);assert(target.interrupts==2);current.canInterrupt=true;
 current.state=0;counter.EffectInterruptCast(0);assert(target.interrupts==2);current.state=SPELL_STATE_PREPARING;current.castTime=0;counter.EffectInterruptCast(0);assert(target.interrupts==2);current.castTime=2000;
 victimInfo.PreventionType=0;counter.EffectInterruptCast(0);assert(target.interrupts==2);victimInfo.PreventionType=1;
 victimInfo.InterruptFlags=0;counter.EffectInterruptCast(0);assert(target.interrupts==2);victimInfo.InterruptFlags=1;
 target.alive=false;counter.EffectInterruptCast(0);assert(target.interrupts==2);target.alive=true;
 counter.effectHandleMode=0;counter.EffectInterruptCast(0);assert(target.interrupts==2);counter.effectHandleMode=1;
 scripts.adjust=-100000;counter.EffectInterruptCast(0);assert(target.interrupts==3&&target.lastDuration==0&&scripts.success==3);
 counter.EffectInterruptCast(0);assert(target.interrupts==3&&scripts.success==3);
}
'''.replace('@DURATION@',str(duration)).replace('@FUNC@',func)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Counterspell EffectInterruptCast: cast/channel, exact DBC duration, school, dead/instant/noninterruptible/flags/phase/no-cast controls and negative duration clamp. Sharedcategory cooldown/threat and hit/immunity handled separately.')
