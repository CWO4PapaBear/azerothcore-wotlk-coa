from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def method(marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
import os,struct
T=Path(os.environ['SHADOWSEER_SCOPE']);records=json.loads((T/'dependency-records.json').read_text());ids=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells']
b=(T/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);dur={r[0]:r[1] for r in struct.iter_unpack('<Iiii',b[20:20+n*z])}
rows=[]
for id in ids:
 f=records[str(id)]['fields']
 for slot in range(3):
  if f[95+slot]!=8:continue
  assert f[98+slot]>0 and dur[f[40]]>0
  rows.append({'duration':dur[f[40]],'amplitude':f[98+slot],'initial':bool(f[9]&512)})
assert len(rows)==9
cases=''.join(f'Run({r["duration"]},{r["amplitude"]},{str(r["initial"]).lower()});' for r in rows)
code=r'''
#include <cassert>
#include <cstdint>
#include <list>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int SPELL_ATTR5_EXTRA_INITIAL_PERIOD=512;
struct Unit{};struct Info{bool initial=false;bool HasAttribute(int)const{return initial;}};
struct Aura{int duration=0,maximum=0;int GetDuration(){return duration;}int GetMaxDuration(){return maximum;}bool IsPassive(){return false;}bool IsPermanent(){return false;}};
struct AuraApplication{bool effect=true;bool HasEffect(int){return effect;}};
struct AuraEffect{bool m_isPeriodic=true;int32 m_periodicTimer=0;uint32 m_tickNumber=0,m_amplitude=0;Aura* base;Info const* m_spellInfo;AuraApplication app;uint32 delivered=0,updates=0;Aura* GetBase()const{return base;}int GetEffIndex()const{return 0;}void GetApplicationList(std::list<AuraApplication*>& out){out.push_back(&app);}void UpdatePeriodic(Unit*){++updates;}void PeriodicTick(AuraApplication*,Unit*){++delivered;}int32 GetTotalTicks()const;void Update(uint32,Unit*);};
@METHODS@
void Run(int duration,int amplitude,bool initial){Aura base{duration,duration};Info info{initial};AuraEffect e{true,initial?0:amplitude,0,uint32(amplitude),&base,&info,{},0,0};uint32 expected=duration/amplitude+(initial?1:0);assert(e.GetTotalTicks()==int(expected));e.Update(0,nullptr);assert(e.delivered==unsigned(initial));e.Update(amplitude-1,nullptr);assert(e.delivered==unsigned(initial));e.Update(1,nullptr);assert(e.delivered==unsigned(initial)+1);if(duration>=amplitude)e.Update(duration-amplitude,nullptr);assert(e.delivered==expected);e.Update(duration+amplitude,nullptr);assert(e.delivered==expected);AuraEffect cancelled{true,amplitude,0,uint32(amplitude),&base,&info,{},0,0};base.duration=-1;cancelled.Update(duration,nullptr);assert(cancelled.delivered==0);base.duration=duration;cancelled.app.effect=false;cancelled.Update(duration,nullptr);assert(cancelled.delivered==0);AuraEffect burst{true,initial?0:amplitude,0,uint32(amplitude),&base,&info,{},0,0};burst.Update(duration,nullptr);assert(burst.delivered==expected);}
int main(){@CASES@}
'''.replace('@METHODS@',method('void AuraEffect::Update(')+'\n'+method('int32 AuraEffect::GetTotalTicks(')).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS9ConsumeShadows exactfrozenperiods throughwhole nativeAuraEffectUpdate/GetTotalTicks firsttick/count/catchup/finitecap/cancel/removedapplication; actualhealingpayload qualified separately.')
