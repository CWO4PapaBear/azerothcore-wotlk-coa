from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as d:
    exe=Path(d)/'check'
    subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(R/'src/server/coa'),str(Path(__file__).with_name('native_test.cpp')),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('PASS combat pet persistence defaults, none, all supported pets and invalid inputs')

subprocess.run(['python3',str(Path(__file__).with_name('catalog_test.py')),str(R)],check=True)
