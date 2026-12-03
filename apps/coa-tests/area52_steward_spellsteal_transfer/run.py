from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(source,start):
    a=source.index(start);b=source.index('{',a)+1;depth=1
    while depth:depth+=(source[b]=='{')-(source[b]=='}');b+=1
    return source[a:b]
def main():
    source=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text()
    code=Path(__file__).with_name('harness.cpp').read_text().replace('@TRANSFER@',extract(source,'void Unit::RemoveAurasDueToSpellBySteal('))
    with tempfile.TemporaryDirectory() as d:
        cpp=Path(d)/'transfer.cpp';exe=Path(d)/'transfer';cpp.write_text(code)
        subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
    print('PASS native Spellsteal transfer: duration cap/permanent conversion, copied effect amounts and recalc mask, periodic reset, charge/stack removal, ownership and existing-aura protection. Narrow creation/storage adapters; repeat transfer diagnostic is explicitly reported.')
if __name__=='__main__':main()
