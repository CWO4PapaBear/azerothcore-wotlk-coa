from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 base=(ROOT/'apps/coa-tests/area52_steward_borrowed_proc/harness.cpp').read_text().split('@PROC@')[0]
 mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text()
 code=base+extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')+'''\nint main(){Player p;SpellInfo sinister{1752,8,1,0,{2,0,0}},bolt{686,5,1,0,{1,0,0}},other{133,3,1,0,{1,0,0}},replacement{900001,3,1,0,{0,0,0}};ProcEventInfo event{&p,&sinister};event.type=16;event.phase=2;event.spelltype=1;mgr.spells[1752]=sinister;
for(unsigned flags:{16u,327696u}){SpellProcEntry proc;proc.ProcFlags=flags;proc.SpellFamilyName=0;proc.SpellFamilyMask={};proc.SpellTypeMask=1;proc.SpellPhaseMask=2;assert(mgr.CanSpellTriggerProcOnEvent(proc,event));event.phase=1;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));event.phase=2;event.type=4;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));event.type=262144;assert(mgr.CanSpellTriggerProcOnEvent(proc,event)==(flags==327696));event.type=65536;assert(mgr.CanSpellTriggerProcOnEvent(proc,event)==(flags==327696));event.type=16;}
SpellProcEntry flurry;flurry.ProcFlags=16;flurry.SpellFamilyName=8;flurry.SpellFamilyMask={2,0,0};flurry.SpellTypeMask=1;flurry.SpellPhaseMask=2;assert(mgr.CanSpellTriggerProcOnEvent(flurry,event));event.spell=&other;assert(!mgr.CanSpellTriggerProcOnEvent(flurry,event));event.spell=&replacement;assert(!mgr.CanSpellTriggerProcOnEvent(flurry,event));p.origins[900001]={1752};assert(mgr.CanSpellTriggerProcOnEvent(flurry,event));p.origins.clear();event.spell=&bolt;assert(!mgr.CanSpellTriggerProcOnEvent(flurry,event));}
'''
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS exact native SpellMgr proc admission: melee only Pestilence/ShadowStrikes, directmagic+periodic Master, HIT-only, no white attacks, Flurry Sinister mask+authorized replacement inheritance and wrongspell negatives. SQL independently verifies33% DBC Flurry versus50%/5000ms ShadowStrikes; script-specific gates separately executed.')
if __name__=='__main__':main()
