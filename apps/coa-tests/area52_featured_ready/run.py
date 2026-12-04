from pathlib import Path
import subprocess,tempfile
p=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as d:
 b=Path(d)/'ready'
 subprocess.run(['g++','-std=c++20','-I',str(p.parents[2]/'src/server/coa'),str(p/'harness.cpp'),'-o',str(b)],check=True)
 subprocess.run([str(b)],check=True)
