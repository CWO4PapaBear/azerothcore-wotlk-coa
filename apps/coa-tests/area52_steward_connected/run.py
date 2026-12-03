from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def block(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 gate=block(source,'        if (spell == 986162 || spell == 81389 || spell == 944401)')
 proc=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text()
 dynamic=block(proc,'    if ((spellId == 44404 || spellId == 54486 || spellId == 54488 || spellId == 81389 || spellId == 986164)')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@GATE@',gate).replace('@PROC@',dynamic)
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'connected.cpp';exe=Path(d)/'connected';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual Connected gate negative dependencies and dynamic proc initial-disabled/enabled/repeated/disabled branches; full cold-start dispatcher is a separate integration gate')
if __name__=='__main__':main()
