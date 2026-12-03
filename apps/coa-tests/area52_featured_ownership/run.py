from pathlib import Path
import subprocess
import tempfile

def main():
    root=Path(__file__).resolve().parents[3]
    with tempfile.TemporaryDirectory() as temp:
        binary=Path(temp)/'ownership'
        subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(Path(__file__).with_name('harness.cpp')),'-o',str(binary)],check=True)
        subprocess.run([str(binary)],check=True)
    print('Featured ownership and author policy checks passed')

if __name__=='__main__':
    main()
