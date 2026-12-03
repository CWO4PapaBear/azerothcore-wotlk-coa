from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/coa/Area52Steward.inc').read_text()
 body=source[source.index('namespace Area52Steward'):source.index('class spell_area52_steward_parent')]
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@SOURCE@',body)
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'runtime.cpp';exe=Path(d)/'runtime';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(ROOT/'src/server/coa'),str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS extracted Steward state/cost/stack/ownership/paused-duration functions; API adapter does not qualify dispatch or spell engine')
if __name__=='__main__':main()
