from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('void AuraEffect::HandleProcTriggerSpellAuraProc(');b=s.index('\n}',a)+2;s=s[a:b];a=s.index('    Unit* triggerCaster');native=s[a:s.rfind('}')]
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id,row in records.items():
 f=row['fields']
 for slot in range(3):
  if f[71+slot]!=6 or f[95+slot]!=42 or not f[116+slot]:continue
  assert int(id)!=954194
  child=f[116+slot];assert str(child) in records
  cases.append('{effect.id='+id+';effect.slot='+str(slot)+';effect.info.Effects[effect.slot].TriggerSpell='+str(child)+';manager.rows['+str(child)+'].Id='+str(child)+';for(bool outgoing:{false,true}){event.actor=outgoing?&owner:&other;event.target=&other;unsigned before=owner.calls;effect.HandleProcTriggerSpellAuraProc(&app,event);assert(owner.calls==before+1&&owner.last=='+str(child)+'&&owner.recipient==&other);}manager.rows.erase('+str(child)+');unsigned calls=owner.calls;effect.HandleProcTriggerSpellAuraProc(&app,event);assert(owner.calls==calls);}')
code=r"""
#include <cassert>
#include <map>
using uint32=unsigned;
#define LOG_DEBUG(...) ((void)0)
struct SpellInfo{unsigned Id=0;struct Effect{unsigned TriggerSpell=0;}Effects[3];};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto it=rows.find(id);return it==rows.end()?nullptr:&it->second;}}manager,*sSpellMgr=&manager;
struct Unit{unsigned calls=0,last=0;Unit*recipient=nullptr;void CastSpell(Unit*t,SpellInfo const*i,bool triggered,void*,void const*){assert(triggered);++calls;last=i->Id;recipient=t;}};
struct AuraApplication{Unit*target;Unit*GetTarget(){return target;}};
struct ProcEventInfo{Unit*actor,*target;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}};
struct AuraEffect{unsigned id=0,slot=0;SpellInfo info;unsigned GetId(){return id;}unsigned GetEffIndex(){return slot;}SpellInfo const*GetSpellInfo(){return &info;}void HandleProcTriggerSpellAuraProc(AuraApplication*aurApp,ProcEventInfo&eventInfo){@NATIVE@}};
int main(){Unit owner,other;AuraApplication app{&owner};ProcEventInfo event{&owner,&other};AuraEffect effect;@CASES@}
""".replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS'+str(len(cases))+' actual captured aura42 trigger slots through exact common native proc dispatcher, outgoing/taken caster selection and missing-child guard. Special954194 is absent and untested; script veto/proc eligibility/RNG and child effects are separate native gates.')
