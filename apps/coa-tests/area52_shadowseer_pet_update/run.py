from pathlib import Path
import subprocess
import tempfile
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
source = (root / 'src/server/game/AI/CoreAI/PetAI.cpp').read_text()
start = source.index('void PetAI::UpdateAI(')
end = source.index('{', start) + 1
depth = 1
while depth:
    depth += (source[end] == '{') - (source[end] == '}')
    end += 1
method = source[start:end].replace('PetAI::', '')
code = Path(__file__).with_name('fixture.cpp.in').read_text().replace('@METHOD@', method).replace('@POLICY@',source[source.index('namespace PetTactics'):source.index('\n}',source.index('namespace PetTactics'))+2])
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'fixture.cpp').write_text(code)
    subprocess.run(['c++', '-std=c++20', str(path / 'fixture.cpp'), '-o', str(path / 'fixture')], check=True)
    subprocess.run([str(path / 'fixture')], check=True)

print('PASS whole native PetAIUpdate with fakeworld/Spell transport: four selected entry labels, dead/nocharm/CC,stay/command/melee, GCD/cooldown/usable/rejected target andfriendly/hostile autocast; targeting helpers andSpell mechanics separately qualified.')
