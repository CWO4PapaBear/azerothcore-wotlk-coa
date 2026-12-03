from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:
  depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 proc=(ROOT/'src/server/coa/AscensionTalentDataProcs.cpp').read_text();proc=proc[proc.index('class spell_area52_waxing_moon_explosion'):]
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@REMOVE@',extract(player,'void Player::RemoveSpellMods(')).replace('@RESTORE@',extract(player,'void Player::RestoreSpellMods(')).replace('@SELECT@',extract(proc,'void Select('))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'helpers.cpp';exe=Path(d)/'helpers';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual charged-modifier remove/restore fallback and Waxing explosion primary ordering/cap; cast/target dispatch separately traced')
if __name__=='__main__':main()
