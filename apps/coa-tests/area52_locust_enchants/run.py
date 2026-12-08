from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/coa/Area52Locust.inc').read_text()
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',source)
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS exact native Locust enchant classes: Poison Bomb initial/pulse attribution, ownership, 0-5 combo point deterministic roll and once-per-cast replacement-aware cooldown; Expunge hit and removal/death/three-stack once guards; metadata and binding admission. Spell hit/immunity, area selection and database persistence remain engine integration gates.')
if __name__=='__main__':main()
