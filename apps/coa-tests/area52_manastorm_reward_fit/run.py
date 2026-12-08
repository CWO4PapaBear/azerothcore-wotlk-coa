from pathlib import Path
import subprocess
import tempfile
root = Path(__file__).resolve().parents[3]
s = (root / 'modules/mod-manastorm-endless/src/ManastormCacheLoot.cpp').read_text()
enum = s[s.index('    enum class ManastormPreferredPrimaryStat'):s.index('    // SharedConstants')]
helpers = s[s.index('    using RewardFit'):s.index('    struct WeightedLootCandidate')]
item = (root / 'src/server/game/Entities/Item/ItemTemplate.h').read_text()
start = item.index('enum ItemModType')
end = item.index('};', start) + 2
program = (Path(__file__).parent / 'harness.cpp').read_text().replace('@ENUM@', enum).replace('@STATS@', item[start:end]).replace('@HELPERS@', helpers)
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'test.cpp').write_text(program)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', str(path / 'test.cpp'), '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('PASS actual reward-fit helpers: primary, tank/healer/DPS, property, suffix and invalid affixes')
