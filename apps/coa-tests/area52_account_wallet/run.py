from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
header = root / 'src/server/coa/Area52WalletAmount.h'
assert header.is_file(), '64-bit wallet amount implementation is missing'
with tempfile.TemporaryDirectory() as directory:
    for source in sorted(Path(__file__).parent.glob('*.cpp')):
        binary = Path(directory) / source.stem
        subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
                        '-fsanitize=undefined', '-fno-sanitize-recover=all',
                        '-I', str(header.parent), str(source), '-o', str(binary)], check=True)
        subprocess.run([str(binary)], check=True)
print('PASS wallet amount and first-login planning: exact64-bit bounds, ownership, source identity, repeat login, mail/escrow and Essence exclusions')
