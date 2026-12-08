from pathlib import Path
import subprocess, tempfile
R=Path(__file__).resolve().parents[3]
source=(R/'src/server/coa/Area52DeadPet.cpp').read_text()
data=(R/'src/server/coa/AscensionTamingData.h').read_text()
code=(Path(__file__).with_name('cleanup.cpp')).read_text()
code=code.replace('@DATA@',data[data.index('namespace AscensionTaming'):data.rindex('#endif')])
code=code.replace('@NATIVE@',source[source.index('namespace Area52DeadPet'):])
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
free=(R/'src/server/coa/AscensionFreePick.cpp').read_text()
assert 'CanChangePetControls' not in free
assert 'CanChangePetControls' not in (R/'src/server/coa/Area52ActiveBuild.cpp').read_text()
assert 'CanChangePetControls' not in (R/'src/server/coa/Area52PrestigeReset.inc').read_text()
taming=(R/'src/server/coa/AscensionTaming.cpp').read_text()
assert 'PLAYERHOOK_ON_UPDATE' in taming and 'Area52DeadPet::Queue(player)' in taming
assert 'Area52DeadPet::Process(player)' in taming
pet=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text()
assert 'DeleteFromDB(m_charmInfo->GetPetNumber(), transaction);' in pet
assert 'CA_UPDATE_ENTRIES_IN_COMBAT' in free or 'player->IsInCombat()' in free
print('PASS integration: deferred update hook, persisted queue, removal gates superseded, existing combat restrictions retained, pet deletion honors supplied transaction.')
