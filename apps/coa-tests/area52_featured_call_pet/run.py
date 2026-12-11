from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
here=Path(__file__).parent
source=(r/'src/server/coa/Area52DraftPet.inc').read_text()
code=(here/'lifecycle.cpp').read_text().replace('@SOURCE@',source)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'main.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-I',str(r/'src/server/coa'),str(p/'main.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
