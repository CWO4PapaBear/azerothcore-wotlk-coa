from pathlib import Path
import ast,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
base=ast.parse((root/'apps/coa-tests/area52_crusader_proc_admission/run.py').read_text())
code=next(n.value.value for n in base.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets))
code=code[:code.index('unsigned Produce(')]
h=(root/'src/server/game/Spells/SpellMgr.h').read_text();m=(root/'src/server/game/Spells/SpellMgr.cpp').read_text()
code=code.replace('@@ENUMS@@','\n'.join(block(h,'enum '+n)+';' for n in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])).replace('@@FUNC@@',block(m,'bool SpellMgr::CanSpellTriggerProcOnEvent('))
code+=r'''
int main(){SpellMgr manager;SpellInfo hit{1234,0,{},1,0};SpellProcEntry shield;shield.ProcFlags=139944;shield.AttributesMask=PROC_ATTR_TRIGGERED_CAN_PROC;shield.SpellFamilyName=0;shield.SpellTypeMask=PROC_SPELL_TYPE_DAMAGE;
for(unsigned flag:{PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK,PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS,PROC_FLAG_TAKEN_RANGED_AUTO_ATTACK,PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS,PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG,PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG}){
 ProcEventInfo event;event.spell=&hit;event.type=flag;
 assert(manager.CanSpellTriggerProcOnEvent(shield,event));event.hit=PROC_HIT_CRITICAL;assert(manager.CanSpellTriggerProcOnEvent(shield,event));event.hit=PROC_HIT_MISS;assert(!manager.CanSpellTriggerProcOnEvent(shield,event));event.hit=PROC_HIT_NORMAL;if(flag & SPELL_PROC_FLAG_MASK){event.spellType=PROC_SPELL_TYPE_HEAL;assert(!manager.CanSpellTriggerProcOnEvent(shield,event));}
}
for(unsigned flag:{PROC_FLAG_DONE_MELEE_AUTO_ATTACK,PROC_FLAG_TAKEN_PERIODIC,PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_POS,PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_POS}){ProcEventInfo event;event.spell=&hit;event.type=flag;assert(!manager.CanSpellTriggerProcOnEvent(shield,event));}
}
'''
b=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);ids={52127,52129,52131,52134,52136,52138,24398,33736,57960};found={}
for i in range(n):
 r=struct.unpack_from('<234I',b,20+i*z)
 if r[0] in ids:found[r[0]]=r
assert found.keys()==ids
for r in found.values():assert r[34]==139944 and r[36]==5 and r[95]==42 and r[96]==85 and r[116]
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native proc admission for9 Water Shield ranks: incoming direct melee/ranged/magic hits normal/critical; reject misses/heals/outgoing/periodic. DBC5charges/trigger/regen slots checked. SQL3500ms ICD, actual mana restoration and charge depletion remain separate.')
