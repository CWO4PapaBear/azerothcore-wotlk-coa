
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
def extract(path, signature):
    text = (root/path).read_text()
    start = text.index(signature)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]
player_path = 'src/server/game/Entities/Player/Player.cpp'
player = '\n'.join(extract(player_path, signature) for signature in [
    'static bool IsKeptInClientSpellbookWhenSuperseded(', 'static void ReplaceSpellOnActionButtons(',
    'uint32 Player::GetClientShownSupersededSpell(',
    'bool Player::addSpell(', 'void Player::SendLearnPacket(', 'void Player::SetTemporarySpellReplacement(',
    'uint32 Player::GetRegisteredTemporarySpellReplacement(', 'uint32 Player::GetTemporarySpellReplacement('])
carnage_path = 'src/server/coa/Area52Carnage.inc'
carnage = '\n'.join(extract(carnage_path, signature) for signature in [
    'bool Relevant(', 'bool Equipped(', 'void Clear(', 'void Synchronize('])
grant = extract('src/server/coa/AscensionMysticEnchant.cpp','void SetGrantedSpell(')
native = (root/player_path).read_text()
start = native.index('    if (!onlyTemporary && removeSpecMask == SPEC_MASK_ALL && IsInWorld() && !HasSpell(spell_id))')
end = native.index('\n}\n',start)
cleanup = native[start:end]
fixture = Path(__file__).with_name('fixture.cpp').read_text()
program = fixture.replace('@PLAYER@',player).replace('@CARNAGE@',carnage).replace('@GRANT@',grant).replace('@CLEANUP@',cleanup)
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    (out/'test.cpp').write_text(program)
    compiler = shutil.which(os.environ.get('CXX','c++'))
    assert compiler
    subprocess.run([compiler,'-std=c++20','-I'+str(root/'src/server/coa'),str(out/'test.cpp'),'-o',str(out/'test')],check=True)
    subprocess.run([str(out/'test')],check=True)
print('Native complete addSpell, grant ownership, temporary-replacement/learn/remove packet producers, Carnage synchronization and removal action cleanup execute. Spell storage insertion/removal side effects, session transport and client packet application are deterministic adapters; rendered in-game action bars remain owner acceptance.')
