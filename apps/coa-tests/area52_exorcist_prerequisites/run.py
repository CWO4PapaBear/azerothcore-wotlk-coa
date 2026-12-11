from pathlib import Path
import os
import struct
import subprocess
import tempfile


def block(text, marker):
    start = text.index(marker)
    opening = text.index('{', start)
    end, depth = opening + 1, 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]


def native():
    root = Path(__file__).resolve().parents[3]
    source = (root/'src/server/coa/AscensionMysticKnightEpics.cpp').read_text()
    code = Path(__file__).with_name('native.cpp').read_text()
    code = code.replace('REPLACEMENT', block(source, 'void Replacement('))
    code = code.replace('SYNCHRONIZE', block(source, 'void Synchronize('))
    code = code.replace('REFRESH', block(source[source.index('class EpicPlayer'):], 'void Refresh('))
    raw = (Path(os.environ['COA_DBC_DIR'])/'Spell.dbc').read_bytes()
    magic, count, fields, size, strings = struct.unpack_from('<4s4I', raw)
    assert magic == b'WDBC' and fields == 234 and size == 936
    wanted = dict(zip([986281,986347,986348,986349,986350,986351,986352,986353,986354,986355],
                      [30,32,40,47,52,58,62,66,72,76]))
    seen = {}
    for i in range(count):
        offset = 20+i*size
        sid = struct.unpack_from('<I', raw, offset)[0]
        if sid in wanted:
            seen[sid] = struct.unpack_from('<I', raw, offset+39*4)[0]
    assert seen == wanted
    with tempfile.TemporaryDirectory() as temp:
        cpp = Path(temp)/'test.cpp'
        cpp.write_text(code)
        exe = Path(temp)/'test'
        subprocess.run(['c++','-std=c++20',str(cpp),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True)
    refresh = block(source[source.index('class EpicPlayer'):], 'void Refresh(')
    for spell in (53486,53488,853486):
        assert 'spell == '+str(spell) in refresh
    print('PASS production grant synchronization: actual DBC levels, ten ranks, zero/one/three points, removal/relearning, level rollback, prerequisite loss, independent ownership, both restoration orders, realm isolation')



if __name__ == "__main__":
    native()
