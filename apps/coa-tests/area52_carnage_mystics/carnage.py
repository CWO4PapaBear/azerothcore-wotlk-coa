from pathlib import Path
import os
import shutil
import struct
import subprocess
import tempfile

here=Path(__file__).resolve().parent
root=here.parents[2]
source=root/'src/server/coa/Area52Carnage.inc'
header=root/'src/server/coa/Area52Carnage.h'
assert source.exists() and header.exists(), 'Controller must integrate native Carnage source before qualification'
native=source.read_text()

def extract(signature, text=native):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]

functions='\n'.join(extract(signature) for signature in (
    'bool Equipped(', 'bool Active(', 'void Clear(', 'void Synchronize(', 'void AddBlood(',
    'void Before(', 'void Hit(', 'void Tick(', 'bool CanHeal(', 'void HealBlood('))
program=(here/'carnage.cpp').read_text().replace('@FUNCTIONS@','namespace Area52Carnage {\n'+functions+'\n}')
data = Path(os.environ["CARNAGE_REND_DBC"]).read_bytes()
magic, count, fields, size, _ = struct.unpack_from('<4s4I', data)
assert magic == b'WDBC' and fields == 234 and size == 936
rows = {}
for offset in range(20, 20 + count * size, size):
    row = struct.unpack_from('<234I', data, offset)
    rows[row[0]] = row
sources = [772, 6546, 6547, 6548, 11572, 11573, 11574, 25208, 46845, 47465]
assert rows[772][39] == 1 and rows[986011][39] == 4
program = program.replace('@REND_LEVELS@', ','.join(str(rows[spell][39]) for spell in sources))
program = program.replace('@CARNAGE_LEVELS@', ','.join(str(rows[986011 + index][39]) for index in range(10)))
blood=native[native.index('class aura_area52_carnage_blood'):]
transform=native[native.index('class aura_area52_carnage_transform'):]
callbacks=(here/'carnage_callbacks.cpp').read_text()
callbacks=callbacks.replace('@CHECK@',extract('bool Check(',blood)).replace('@HANDLE@',extract('void Handle(',blood)).replace('@TRANSFORM@',extract('void Apply(',transform))
program=program.replace('@CALLBACKS@',callbacks)
compiler=shutil.which(os.environ.get('CXX','c++'))
assert compiler
with tempfile.TemporaryDirectory(prefix='carnage-mechanic-') as directory:
    out=Path(directory)
    (out/'Area52Carnage.h').write_text(header.read_text())
    (out/'carnage.cpp').write_text(program)
    subprocess.run([compiler,'-std=c++20','-I'+str(out),str(out/'carnage.cpp'),'-o',str(out/'carnage')],check=True)
    subprocess.run([str(out/'carnage')],check=True)
print('Adapters: native AddAura/CastSpell helper effects, cooldown storage and independent grant I/O. Production Carnage eligibility, event decisions, grant requests, threat additions and ICD management execute. Native helper scaling/periodic scheduler, actual binding dispatch and persistent DB cooldown restoration require separate native integration coverage.')
