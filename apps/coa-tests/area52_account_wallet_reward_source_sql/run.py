from pathlib import Path
import ast
import gzip
import hashlib
import os
import re
import subprocess
import time
import uuid

root = Path(__file__).resolve().parents[3]
name = 'area52-reward-source-' + uuid.uuid4().hex[:12]
schema_path = Path(os.environ.get('AREA52_WALLET_REWARD_SCHEMA', Path(__file__).with_name('acore_characters-schema.sql.gz')))
schema_bytes = schema_path.read_bytes()
schema = gzip.decompress(schema_bytes).decode()

def appended(path, begin, end):
    source = (root / path).read_text()
    source = source[source.index(begin):source.index(end, source.index(begin))]
    result = []
    for block in re.findall(r'transaction->Append\((.*?)\);', source, re.S):
        if block.lstrip().startswith('"'):
            result.append(''.join(ast.literal_eval(part) for part in re.findall(r'"(?:[^"\\]|\\.)*"', block)))
    return result

cap = appended('src/server/coa/AscensionBazaarTokenCap.cpp',
               'bool AscensionBazaarTokenCap::AppendReservation(', 'bool AscensionBazaarTokenCap::ConfirmReservation(')
loot = appended('src/server/game/Loot/LootItemStorage.cpp',
                'bool LootItemStorage::AppendStoredLootRemoval(', 'void LootItemStorage::ForgetStoredLootRemoval(')
arena = appended('src/server/game/Battlegrounds/ArenaTeam.cpp',
                 'bool ArenaTeam::AppendWeeklyReset(', 'bool ArenaTeam::FinishWeek(')
database = (root / 'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
delete_loot = re.search(r'PrepareStatement\(CHAR_DEL_ITEMCONTAINER_SINGLE_ITEM, "([^"]+)"', database).group(1)

def query(sql, success=True):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B', 'wallet'],
                            input=sql.encode(), capture_output=True)
    assert (result.returncode == 0) == success, 'Synthetic reward transaction outcome mismatch'
    return result.stdout.decode().strip()

def cap_statements(before, after):
    return ';'.join([cap[0].format(7), cap[1].format(100, after, 7, 100, before), cap[2].format(7), cap[3].format(7)])

def loot_statements(count):
    deletion = delete_loot
    for value in (12, 975001, count, 3):
        deletion = deletion.replace('?', str(value), 1)
    return ';'.join([deletion, loot[0].format(12), loot[1].format(12)])

subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'none',
                '--label', 'area52.fixture=account-wallet', '--memory', '1g', '--tmpfs', '/var/lib/mysql:rw,size=512m',
                '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes', '-e', 'MYSQL_DATABASE=wallet', 'mysql:8.4'],
               check=True, capture_output=True)
try:
    deadline = time.monotonic() + 75
    while time.monotonic() < deadline:
        ready = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e', 'SELECT 1 FROM wallet.dual'],
                               capture_output=True)
        if ready.returncode == 0:
            break
        ready = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e',
                                'SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet"'],
                               capture_output=True)
        if ready.returncode == 0 and ready.stdout.strip() == b'1':
            break
        time.sleep(1)
    else:
        raise AssertionError('Disposable reward database did not become ready')
    for table in ('account_bazaar_token_hourly_cap', 'item_loot_storage', 'arena_team', 'arena_team_member'):
        statement = re.search(r'CREATE TABLE `' + table + r'` \(.*?;', schema, re.S)
        assert statement, 'Required retained table definition missing'
        query(statement.group())
    query((root / 'data/sql/updates/pending_db_characters/rev_20261210_01_area52_wallet_cap_guard.sql').read_text())
    query('''CREATE TABLE delivery(id INT PRIMARY KEY,balance BIGINT UNSIGNED NOT NULL) ENGINE=InnoDB;
INSERT INTO delivery VALUES(7,10);
INSERT INTO account_bazaar_token_hourly_cap VALUES(7,100,4);
INSERT INTO item_loot_storage VALUES(12,975001,8,3,0,0,0,0,0,1,1,0,0);
INSERT INTO arena_team(arenaTeamId,name,weekGames,weekWins) VALUES(31,'Synthetic',10,4);
INSERT INTO arena_team_member(arenaTeamId,guid,weekGames,weekWins) VALUES(31,51,8,3);''')
    query('START TRANSACTION;UPDATE delivery SET balance=balance+3;' + cap_statements(3, 7) + ';COMMIT;', False)
    assert query('SELECT balance FROM delivery') == '10'
    assert query('SELECT earned FROM account_bazaar_token_hourly_cap') == '4'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+3;' + cap_statements(4, 7) + ';COMMIT;')
    assert query('SELECT balance FROM delivery') == '13'
    assert query('SELECT earned FROM account_bazaar_token_hourly_cap') == '7'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+3;' + cap_statements(4, 7) + ';COMMIT;', False)
    assert query('SELECT balance FROM delivery') == '13'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+8;' + loot_statements(7) + ';COMMIT;', False)
    assert query('SELECT balance FROM delivery') == '13'
    assert query('SELECT count FROM item_loot_storage') == '8'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+8;' + loot_statements(8) + ';COMMIT;')
    assert query('SELECT balance FROM delivery') == '21'
    assert query('SELECT COUNT(*) FROM item_loot_storage') == '0'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+8;' + loot_statements(8) + ';COMMIT;', False)
    assert query('SELECT balance FROM delivery') == '21'
    reset = ';'.join([arena[0].format(31, 10, 4), arena[1].format(31), arena[2].format(31),
                      arena[3].format(31, 51, 8, 3), arena[4].format(51), arena[5].format(51)])
    query('START TRANSACTION;UPDATE delivery SET balance=balance+9;' + reset + ';COMMIT;')
    assert query('SELECT balance FROM delivery') == '30'
    print('Retained deployed schema SHA256:', hashlib.sha256(schema_bytes).hexdigest())
    print('Fixture connection:', query('SELECT @@sql_mode,@@character_set_connection,@@collation_connection'))
    assert query('SELECT weekGames FROM arena_team') == '0'
    assert query('SELECT weekGames FROM arena_team_member') == '0'
    query('START TRANSACTION;UPDATE delivery SET balance=balance+9;' + reset + ';COMMIT;', False)
    assert query('SELECT balance FROM delivery') == '30'
    print('PASS actual reward source SQL: cap/loot/weekly source CAS, joined rollback and duplicate rejection')
finally:
    subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)
