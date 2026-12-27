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


def verify(item):
    here = Path(__file__).resolve().parent
    root = Path(os.environ.get('AREA52_STORM_SOURCE_ROOT', here.parents[2]))
    ranks = item['all_ranks']
    assert len(ranks)>=2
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
        'catalog_entry': item['id'],
        'catalog_sha256': hashlib.sha256((Path(os.environ['SHADOWSEER_SCOPE'])/'dbc/CharacterAdvancement.dbc').read_bytes()).hexdigest(),
        'source_sha256': {
            str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (native_path, player_path)
        },
        'scope': 'Extracted native rank authorization, learning guard, restoration fragment, removal predicate and synchronization; selected talent ranks and a synthetic independent-grant input.',
        'limits': 'Adapted Player, known selection store, grant activity and dependency expansion. Own passive rank replacement models Aura::CanStackWith same-caster early rejection; synthetic independent grant tests a structural authorization input, not a new catalog grant. No native modifier magnitude, saved database reader, login dispatch/order, cross-specialization ownership or gameplay proof. Missing-spell/aura cases execute post-world synchronization only.',
    }, sort_keys=True))


if __name__ == '__main__':
    scope=Path(os.environ['SHADOWSEER_SCOPE'])
    entries=[item for item in json.loads((scope/'queue.json').read_text()) if item['kind']=='talent' and item['id']==977]
    assert len(entries)==1
    for item in entries:
        print(item["id"],item["name"],flush=True)
        verify(item)
    print('PASS Everlasting Affliction three-rank lifecycle; native authorization/synchronization, current ranks, removal/relearning, stale/missing passives, independent grants, repeated events and other-mode controls. Adapter limits above apply; saved reader/order and runtime effect magnitude are separate gates.')

