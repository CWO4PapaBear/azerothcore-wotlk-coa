from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/coa/Area52Dependencies.inc').read_text()
proc=extract(source,'class spell_area52_dependency_proc')+';'
proc=proc.replace('class spell_area52_dependency_proc','struct spell_area52_dependency_proc')
prepare=extract(source,'    void OnSpellPrepare(')
damage=extract(source,'    void OnSpellCalculatedTarget(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@PROC@',proc).replace('@PREPARE@',prepare).replace('@DAMAGE@',damage)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS existing Nightfall AuraScript Load/Validate/CheckProc/Handle, all named source roots including Shadowflame DOT, ranks1/2 custom mana25/50, no default double-cast; native cast snapshot and damage hook PvE120/PvP75, pet ownership, unrelated/triggered/missing aura/non-Area52/zero damage controls. Unit cast transport adapted; native proc chance/cooldown, modifier consumption and rank hydration are separate gates.')
