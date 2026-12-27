from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/coa/Area52GapCloserCooldowns.cpp').read_text()
 source='\n'.join(line for line in source.splitlines() if not line.startswith('#include'))
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@SOURCE@',source)
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 assert 'Area52GapCloserCooldowns::Apply(this, spellInfo, itemId, spell, infinityCooldown)' in player
 assert 'i_scstore != sSpellsByCategoryStore.end() && !area52SharedGapCloser' in player
 with tempfile.TemporaryDirectory() as tmp:
  cpp=Path(tmp)/'test.cpp';cpp.write_text(code);exe=Path(tmp)/'test'
  subprocess.run(['c++','-std=c++20',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS production gap helper: eight-second cross-family lock, same-family/replacement exemption, ownership, longer timers, packet deltas and realm/trigger/item/cheat/infinite isolation. Clock/player/packet adapters; charge pool unchanged by helper.')
if __name__=='__main__':main()
