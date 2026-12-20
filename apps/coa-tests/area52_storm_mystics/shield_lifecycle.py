import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile


def function(text, signature):
    start = text.index(signature)
    begin = text.index('{', start)
    depth = 1
    end = begin + 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]


def main():
    here = Path(__file__).resolve().parent
    root = Path(os.environ.get('AREA52_STORM_SOURCE_ROOT', here.parents[2]))
    fixture = Path(os.environ.get('AREA52_STORM_SHIELD_RECORDS', here / 'shield-extra-records.json'))
    captured = json.loads(fixture.read_text())
    catalog = captured['CharacterAdvancement']
    assert catalog['sha256'] == 'c11c370e2fdaebe30b18e6e1983952c18f4f46c4b253f3ad20ca9b392fb06939'
    entries = [row for row in catalog['rows'] if row[0] == 1035]
    assert len(entries) == 1
    row = entries[0]
    ranks = [spell for spell in row[5:14] if spell]
    assert ranks == [51525, 51526, 51527] and row[15] == 1
    native_path = root / 'src/server/coa/AscensionFreePick.cpp'
    player_path = root / 'src/server/game/Entities/Player/Player.cpp'
    native = native_path.read_text()
    player = player_path.read_text()
    functions = '\n'.join(function(native, name) for name in (
        'bool IsTalentRank(',
        'std::set<std::uint32_t> AuthorizedTalentSpells(',
        'bool CanLearnSpell(',
        'static bool SynchronizeStewardTalentHelpers(',
        'static bool SynchronizeThreatCapstones(',
        'bool SynchronizeTalentRanks(',
    ))
    learn = function(player, 'void Player::learnSpell(')
    assert '_learnSpell(spellId, temporary, learnFromSkill, announce)' in learn
    restore = function(player, 'void Player::_learnSpell(')
    begin = restore.index('    if (uint32 nextSpell')
    end = restore.index('    // xinef: if we learn new spell', begin)
    restore = restore[begin:end]
    removal = player[player.index('    if (itr->second->specMask == 0 && (AscensionFreePick::'):]
    removal = removal[:removal.index('\n    {')].strip()[4:-1]
    cpp = (here / 'shield_lifecycle.cpp').read_text()
    for token, value in (
        ('FUNCTIONS', functions),
        ('REMOVAL', removal),
        ('RESTORE', restore),
        ('CATALOG', ','.join(map(str, ranks))),
    ):
        assert cpp.count(token) == 1
        cpp = cpp.replace(token, value)
    with tempfile.TemporaryDirectory() as directory:
        output = Path(directory)
        source = output / 'shield_lifecycle.cpp'
        binary = output / 'shield_lifecycle'
        source.write_text(cpp)
        subprocess.run([
            'g++', '-std=c++20', '-Wall', '-Wextra', '-Werror',
            '-Wno-misleading-indentation', str(source), '-o', str(binary),
        ], check=True)
        subprocess.run([str(binary)], check=True)
    print(json.dumps({
        'catalog_entry': 1035,
        'catalog_sha256': catalog['sha256'],
        'source_sha256': {
            str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (native_path, player_path)
        },
        'scope': 'Extracted native rank authorization, learning guard, restoration fragment, removal predicate and synchronization; selected Static Shock ranks and a synthetic independent-grant input.',
        'limits': 'Adapted Player, known selection store, grant activity and dependency expansion. Own passive rank replacement models Aura::CanStackWith same-caster early rejection; synthetic independent grant tests a structural authorization input, not a new catalog grant. No native modifier magnitude, saved database reader, login dispatch/order, cross-specialization ownership or gameplay proof. Missing-spell/aura cases execute post-world synchronization only.',
    }, sort_keys=True))


if __name__ == '__main__':
    main()

