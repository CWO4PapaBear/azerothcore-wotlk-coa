from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=source.index('    bool const area52Clearcasting = GetId()');b=source.index('    // do checks using conditions table',a);guard=source[a:b].replace('const_cast<Aura*>','const_cast<ChargeAura*>')
 base=(ROOT/'apps/coa-tests/area52_steward_borrowed_proc/harness.cpp').read_text().split('@PROC@')[0]
 base=base.replace('#include <vector>','#include <vector>\n#include <set>\nstruct ChargeAura;struct Cast{std::set<ChargeAura*>m_appliedMods;};using Spell=Cast;')
 base=base.replace('bool IsAffected(uint32','bool resourceFree=false;bool HasAttribute(unsigned)const{return resourceFree;}bool IsAffected(uint32')
 base=base.replace('struct ProcEventInfo{','struct ProcEventInfo{Cast*cast=nullptr;Cast const*GetProcSpell(){return cast;}')
 base=base.replace('struct SpellMgr{','struct SpellMgr{SpellProcEntry trance;SpellProcEntry const*GetSpellProcEntryForActor(uint32,Player*)const{return &trance;}')
 code=base+extract((ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text(),'bool SpellMgr::CanSpellTriggerProcOnEvent(')+'''
#define ASSERT(x) assert(x)
using TimePoint=int;constexpr unsigned PROC_ATTR_REQ_SPELLMOD=8,PROC_ATTR_USE_STACKS_FOR_CHARGES=16,SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES=1;struct AuraApplication{};
struct ChargeAura{Player*player;unsigned m_procCharges=1;bool removed=false,prepare=true;unsigned updates=0,cooldowns=0;Player*GetCaster()const{return player;}unsigned GetId()const{return 17941;}bool IsUsingCharges()const{return true;}unsigned GetCharges()const{return m_procCharges;}bool CallScriptPrepareProcHandlers(AuraApplication*,ProcEventInfo&){return prepare;}void SetNeedClientUpdateForTargets(){++updates;}void AddProcCooldown(SpellProcEntry const*,int){++cooldowns;}void Remove(){removed=true;}void ModStackAmount(int){assert(false);}bool check(ProcEventInfo&eventInfo)const{auto*procEntry=&mgr.trance;if(!m_procCharges||!mgr.CanSpellTriggerProcOnEvent(*procEntry,eventInfo))return false;@GUARD@ return true;}void PrepareProcToTrigger(AuraApplication*,ProcEventInfo&,TimePoint);void ConsumeProcCharges(SpellProcEntry const*);};
@PREPARE@
@CONSUME@
int main(){Player player;SpellInfo bolt{686,5,1,0,{1,0,0}},seed{27243,5,1,0,{0,16,0}},wrong{133,3,1,0,{1,0,0}};mgr.trance.ProcFlags=65536;mgr.trance.AttributesMask=8;mgr.trance.SpellFamilyName=5;mgr.trance.SpellFamilyMask={1,16,0};mgr.trance.SpellTypeMask=1;mgr.trance.SpellPhaseMask=1;mgr.trance.HitMask=0;Cast cast;ProcEventInfo event;event.actor=&player;event.spell=&bolt;event.type=65536;event.phase=1;event.spelltype=1;event.cast=&cast;ChargeAura aura{&player};assert(!aura.check(event));cast.m_appliedMods.insert(&aura);assert(aura.check(event));event.phase=2;assert(!aura.check(event));event.phase=1;event.spell=&wrong;assert(!aura.check(event));event.spell=&seed;assert(aura.check(event));event.spell=&bolt;AuraApplication app;aura.PrepareProcToTrigger(&app,event,0);assert(aura.m_procCharges==0&&aura.updates==1&&aura.cooldowns==1);aura.ConsumeProcCharges(&mgr.trance);assert(aura.removed&&!aura.check(event));ChargeAura cancel{&player};cancel.prepare=false;cancel.PrepareProcToTrigger(&app,event,0);assert(cancel.m_procCharges==1&&!cancel.updates);ChargeAura free{&player};bolt.resourceFree=true;free.PrepareProcToTrigger(&app,event,0);assert(free.m_procCharges==1);}
'''
 code=code.replace('@GUARD@',guard).replace('@PREPARE@',extract(source,'void Aura::PrepareProcToTrigger(').replace('Aura::','ChargeAura::')).replace('@CONSUME@',extract(source,'void Aura::ConsumeProcCharges(').replace('Aura::','ChargeAura::'))
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS actual native Nightfall proc admission+REQ_SPELLMOD branch+PrepareProcToTrigger+ConsumeProcCharges: Bolt/Seed CASTonly, unused/wrongspell/HIT reject, usedonecharge decrement/removal, repeated rejection, preparecancellation andno-resource-consume exception. Aura hooks and combat adapted; OnPrepare/BeforeEffects/CAST ordering independently checked.')
if __name__=='__main__':main()
