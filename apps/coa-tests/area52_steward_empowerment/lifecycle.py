from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 a=source.index('void Synchronize(Player* player)');b=source.index('    Area52Arcanist::Synchronize(player);',a)
 body=source[a:b]+'}\n'
 code=Path(__file__).with_name('lifecycle.cpp').read_text().replace('SYNCHRONIZE',body)
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'life.cpp';exe=Path(d)/'life';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS extracted Mystic Synchronize aura application/removal/copy lifecycle; excludes DB and grants tail')
if __name__=='__main__':main()
