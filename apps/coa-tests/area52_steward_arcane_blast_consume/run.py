from pathlib import Path
import ast,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
base=ast.parse((root/'apps/coa-tests/area52_crusader_proc_admission/run.py').read_text());code=next(n.value.value for n in base.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets));code=code[:code.index('unsigned Produce(')]
h=(root/'src/server/game/Spells/SpellMgr.h').read_text();m=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
code=code.replace('@@ENUMS@@','\n'.join(block(h,'enum '+n)+';' for n in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])).replace('@@FUNC@@',block(m,'bool SpellMgr::CanSpellTriggerProcOnEvent('))
code=code.replace('struct SpellMgr{','struct SpellMgr{SpellProcEntry entry;SpellProcEntry const*GetSpellProcEntryForActor(unsigned,Player*)const{return &entry;}')
code+=r'''
using uint8=std::uint8_t;using TimePoint=int;
constexpr int MAX_SPELL_EFFECTS=3,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=999;
#define ASSERT(x) assert(x)
SpellMgr manager;auto*sSpellMgr=&manager;
struct AuraApplication{bool HasEffect(int i){return i==0||i==1;}};
struct Effect{int calls=0;void HandleProc(AuraApplication*,ProcEventInfo&){++calls;}};
struct Aura{int m_procCharges=1,stacks=4,updates=0,cooldowns=0,after=0;bool removed=false,prepare=true;Player owner;Effect effects[3];bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return prepare;}bool IsUsingCharges(){return true;}void SetNeedClientUpdateForTargets(){++updates;}int GetId(){return 36032;}Unit*GetCaster(){return &owner;}void AddProcCooldown(SpellProcEntry const*,TimePoint){++cooldowns;}bool CallScriptProcHandlers(AuraApplication*,ProcEventInfo&){return false;}Effect*GetEffect(int i){return &effects[i];}void CallScriptAfterProcHandlers(AuraApplication*,ProcEventInfo&){++after;}void ModStackAmount(int n){stacks+=n;}int GetCharges(){return m_procCharges;}void Remove(){removed=true;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void TriggerProcOnEvent(uint8,AuraApplication*,ProcEventInfo&);void ConsumeProcCharges(SpellProcEntry const*);};
@METHODS@
void Check(SpellInfo const&spell,bool expected){ProcEventInfo event;event.spell=&spell;event.type=65536;event.phase=PROC_SPELL_PHASE_CAST;event.spellType=PROC_SPELL_TYPE_NO_DMG_HEAL;assert(manager.CanSpellTriggerProcOnEvent(manager.entry,event)==expected);Aura aura;AuraApplication app;if(expected){aura.PrepareProcToTrigger(&app,event,0);assert(aura.m_procCharges==0&&!aura.removed);aura.TriggerProcOnEvent(3,&app,event);assert(aura.removed&&aura.stacks==4&&aura.effects[0].calls==1&&aura.effects[1].calls==1&&aura.after==1);}else{assert(aura.m_procCharges==1&&!aura.removed);}event.phase=PROC_SPELL_PHASE_HIT;assert(!manager.CanSpellTriggerProcOnEvent(manager.entry,event));}
int main(){manager.entry.ProcFlags=65536;manager.entry.SpellFamilyName=3;manager.entry.SpellFamilyMask={4096,32768,0};manager.entry.SpellTypeMask=0;manager.entry.SpellPhaseMask=PROC_SPELL_PHASE_CAST;manager.entry.AttributesMask=0;@CASES@}
'''
native='\n'.join(block(aura,x) for x in ['void Aura::PrepareProcToTrigger(','void Aura::TriggerProcOnEvent(','void Aura::ConsumeProcCharges('])
cases=[]
for x in json.loads(Path(__file__).with_name('arcane-blast-proc-records.json').read_text()):
 r=x['record'];cases.append(f'Check(SpellInfo{{{r[0]},{r[208]},flag96({r[209]}u,{r[210]}u,{r[211]}u),{r[213]},0}},{str(x["name"]=="Arcane Missiles").lower()});')
code=code.replace('@METHODS@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Arcane Blast proc admission and native Prepare/Trigger/Consume charges: all13Missiles parent casts consume one charge and remove entire4stack aura; own Blast and DruidStarfire excluded by native proc family masks; HIT phase does not consume. Exact proc metadata36032 uses Mage4096/32768,CAST,1DBCcharge. No broad all-Arcane-spell consumption claim.')
