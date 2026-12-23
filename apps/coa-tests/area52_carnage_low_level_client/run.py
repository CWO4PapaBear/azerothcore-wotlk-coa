
from pathlib import Path
import hashlib
import json
import struct
import subprocess
import sys
import tempfile

import os
T = Path(os.environ["CARNAGE_TEST_INPUTS"])
D = T / 'client-work'
receipts = json.loads((D / 'changes.json').read_text())
descriptions = {}
for side in ['client', 'server']:
    before = (D / (side + '.Spell.before.dbc')).read_bytes()
    after = (D / (side + '.Spell.dbc')).read_bytes()
    magic, count, fields, size, old_pool_size = struct.unpack_from('<4s4I', before)
    header = struct.unpack_from('<4s4I', after)
    assert header[:4] == (magic, count, fields, size) == (b'WDBC', count, 234, 936)
    old_pool = before[20 + count * size:]
    new_pool = after[20 + count * size:]
    assert new_pool[:old_pool_size] == old_pool
    changed, restored, texts = [], [], {}
    for index in range(count):
        offset = 20 + index * size
        old = list(struct.unpack_from('<234I', before, offset))
        new = list(struct.unpack_from('<234I', after, offset))
        if old != new:
            assert old[0] in {986008, 986011}
            assert [i for i in range(fields) if old[i] != new[i]] == [170]
            start = new[170]
            texts[new[0]] = new_pool[start:new_pool.index(0, start)].decode()
            changed.append(new[0])
            new[170] = old[170]
        restored.append(struct.pack('<234I', *new))
    assert set(changed) == {986008, 986011}
    assert struct.pack('<4s4I', magic, count, fields, size, old_pool_size) + b''.join(restored) + old_pool == before
    root, rend = texts[986008], texts[986011]
    assert root.index('Maul') < root.index('If you reach max stacks,') < root.index('Requires Taste for Blood (Rank 3)')
    assert root.index('Requires Taste for Blood (Rank 3)') < root.index('Taste for Blood now empowers')
    assert '|cffff0000Requires Bear Form|r' in root
    assert '|cffff0000Requires Rend|r' in rend
    assert '@req:56638@' not in root and '50%' in root and '20%' in root and '33%' in root and '12 times' in root
    descriptions[side] = root + '\n' + rend
    assert hashlib.sha256(after).hexdigest() == receipts[side]['after_sha256']
sys.path.insert(0, str(T / 'mpq_lib'))
from lib.mpq import MPQArchive
patch = receipts['client_files']['patch']
assert hashlib.sha256((D/'patch-E.MPQ').read_bytes()).hexdigest()==patch['after_sha256']
assert hashlib.sha256((D/'TesterCertification.lua').read_bytes()).hexdigest()==receipts['client_files']['helper']['after_sha256']
with MPQArchive(D / 'patch-E.MPQ') as candidate:
    assert candidate.read_file(receipts['client_files']['changed_member']) == (D / 'client.Spell.dbc').read_bytes()
lua = T / 'test-runtime/lua-5.1.5/src'
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    sources = [p for p in sorted(lua.glob('*.c')) if p.name not in {'luac.c', 'print.c'}]
    subprocess.run(['cc', '-w', '-O2', '-DLUA_USE_POSIX', '-I'+str(lua), *map(str, sources), '-lm', '-ldl', '-o', str(out / 'lua')], check=True)
    (out / 'tooltip.txt').write_text(descriptions['client'])
    subprocess.run([str(out / 'lua'), str(Path(__file__).with_name('requirements.lua')), str(D / 'TesterCertification.lua'), str(out / 'tooltip.txt')], check=True)
print('PASS paired descriptions, two-record-only merge, other fields preserved, exact rollback and installed MPQ matches the activated receipt. Rendered game UI acceptance remains with owner.')
