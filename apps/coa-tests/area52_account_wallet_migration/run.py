from pathlib import Path
import json
import re
import subprocess
import tempfile
import time
import uuid

root = Path(__file__).resolve().parents[3]
task = Path('/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/realm-account-wallet-20261210')
name = 'area52-wallet-migration-' + uuid.uuid4().hex[:12]


def query(sql, success=True):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '--default-character-set=utf8mb4', '-N', '-B', '--raw', 'wallet'],
                            input=sql.encode(), capture_output=True)
    assert (result.returncode == 0) == success, 'Unexpected migration query result: ' + result.stderr.decode()[:350] + ' fixture trace: ' + result.stdout.decode()[-500:]
    return result.stdout.decode().strip()


def literal(value):
    if isinstance(value, int):
        return str(value)
    return "CONVERT(0x" + value.encode().hex() + " USING utf8mb4)" if value else "''"


def prepared(sql, values):
    assignments = ','.join('@p' + str(i) + '=' + literal(value) for i, value in enumerate(values))
    names = ','.join('@p' + str(i) for i in range(len(values)))
    return "PREPARE w FROM '" + sql.replace("'", "''") + "'; SET " + assignments + '; EXECUTE w USING ' + names + '; DEALLOCATE PREPARE w;'


def metadata(sql, numeric_columns):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '--default-character-set=utf8mb4',
                             '--column-type-info', '-vvv', '-t', 'wallet'], input=sql.encode(), capture_output=True)
    assert result.returncode == 0, 'Prepared metadata fixture failed'
    types = re.findall(r'^Type:\s+(\w+)', result.stdout.decode(), re.M)
    assert types[:numeric_columns] == ['LONGLONG'] * numeric_columns, 'Unexpected native column widths: ' + repr(types)


with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    header = root / 'src/server/database/Database/Implementation/Area52WalletMigrationStatements.h'
    names = re.findall(r'inline constexpr char (\w+)\[\]', header.read_text())
    all_names = names + ['EnsureBalanceSql', 'RecordOperationSql', 'ApplyOperationSql']
    source = '#include "Area52WalletMigrationStatements.h"\n#include "Area52WalletStatements.h"\n#include <iostream>\nint main(){\n'
    source += '\n'.join('std::cout << Area52::Wallet::' + item + ' << "\\n";' for item in all_names) + '\n}\n'
    (temp / 'statements.cpp').write_text(source)
    subprocess.run(['c++', '-std=c++20', '-I', str(header.parent), str(temp / 'statements.cpp'), '-o', str(temp / 'statements')], check=True)
    statements = dict(zip(all_names, subprocess.check_output([str(temp / 'statements')]).decode().splitlines()))

subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'none', '--label', 'area52.fixture=wallet-migration',
                '--memory', '1g', '--tmpfs', '/var/lib/mysql:rw,size=512m', '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes',
                '-e', 'MYSQL_DATABASE=wallet', 'mysql:8.4'], check=True, capture_output=True)
try:
    deadline = time.monotonic() + 75
    while time.monotonic() < deadline:
        result = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e',
                                 'SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet" AND @@skip_networking=0'], capture_output=True)
        if result.returncode == 0 and result.stdout.strip() == b'1':
            break
        time.sleep(1)
    else:
        raise AssertionError('Synthetic migration database did not become ready')
    schema = (task / 'development-character-schema.tsv').read_text()
    for definition in re.findall(r'CREATE TABLE `[^`]+` \(.*?\) ENGINE=[^\n]+', schema, re.S):
        query(definition + ';')
    query((root / 'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    required = []
    char_def = schema.split('characters\tCREATE TABLE `characters` (')[1].split(') ENGINE=')[0]
    for line in char_def.splitlines():
        if 'NOT NULL' in line and 'DEFAULT' not in line and line.startswith('  `'):
            column = line.split('`')[1]
            if column != 'guid':
                required.append((column, "''" if any(kind in line for kind in ('text', 'char', 'blob')) else '0'))
    columns = 'guid,account,name,money,totalHonorPoints,arenaPoints,deleteInfos_Account'
    columns += ''.join(',`' + column + '`' for column, value in required if column not in columns.split(','))
    extra = ''.join(',' + value for column, value in required if column not in 'guid,account,name,money,totalHonorPoints,arenaPoints,deleteInfos_Account'.split(','))
    query(f"INSERT INTO characters ({columns}) VALUES (1,7,'Alpha',100,10,5,NULL{extra}),(2,0,'',200,20,15,7{extra}),(3,8,'Other',999,0,0,NULL{extra}),(4,7,'Empty',0,0,0,NULL{extra});")
    query("INSERT INTO item_instance(guid,itemEntry,owner_guid,count,enchantments,text) VALUES (100,975001,1,50,'','é Rune'),(101,975001,2,25,'','bank'),(102,975001,1,30,'','mail'),(103,975001,1,40,'','auction'),(104,383080,1,9,'','essence');")
    query('INSERT INTO character_inventory VALUES (1,0,118,100),(2,12,9,101),(1,0,119,104); INSERT INTO mail_items VALUES (1,102,1); INSERT INTO auctionhouse(id,itemguid,itemowner) VALUES (1,103,1);')
    metadata(prepared(statements['CHAR_SEL_A52_WALLET_LEGACY_SQL'], [7] * 8), 6)
    metadata(prepared(statements['CHAR_SEL_A52_WALLET_MIGRATION_SQL'], [52, 7]), 1)
    registrations = (root / 'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
    for label, values in [('BALANCES', [52, 7]), ('RECEIPT', [52, 7, 'a' * 32])]:
        match = re.search(r'PrepareStatement\(CHAR_SEL_A52_WALLET_' + label + r',\s*((?:"[^"\n]*"\s*)+), CONNECTION_ASYNC\);', registrations)
        assert match, 'Wallet prepared read registration missing'
        read_sql = ''.join(json.loads(s) for s in re.findall(r'"[^"\n]*"', match[1]))
        metadata(prepared(read_sql, values), 4)
    lock_sql = 'SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED; START TRANSACTION;'
    lock_sql += prepared(statements['CHAR_INS_A52_WALLET_MIGRATION_SQL'], [52, 7, 7, 7])
    lock_sql += "SELECT 'locked'; DO SLEEP(3); ROLLBACK;"
    locker = subprocess.Popen(['docker', 'exec', '-i', name, 'mysql', '-uroot', '--unbuffered', '-N', 'wallet'],
                              stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    locker.stdin.write(lock_sql.encode())
    locker.stdin.close()
    assert locker.stdout.readline().strip() == b'locked', 'Account guard could not acquire its fixture lock'
    blocked = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', 'wallet'],
        input=b'SET innodb_lock_wait_timeout=1; UPDATE characters SET online=1 WHERE guid=4;', capture_output=True)
    assert blocked.returncode != 0 and b'1205' in blocked.stderr, 'Account guard failed to lock the zero-balance character'
    assert locker.wait(timeout=15) == 0
    assert query('SELECT online FROM characters WHERE guid=4;') == '0'
    raw = query(prepared(statements['CHAR_SEL_A52_WALLET_LEGACY_SQL'], [7] * 8))
    sources = []
    for line in raw.splitlines():
        fields = line.split('\t')
        if fields[0] == '1' or fields[4] == '383080':
            continue
        sources.append([int(value) for value in fields[1:6]] + [fields[6]])
    assert len(sources) == 8
    assert all(source[1] not in (102, 103) for source in sources if source[0] == 1)
    credit = {}
    sql = 'START TRANSACTION;' + prepared(statements['CHAR_INS_A52_WALLET_MIGRATION_SQL'], [52, 7, 7, 7])
    for kind, identity, character, currency, amount, snapshot in sources:
        label = {0: 'GOLD', 5: 'HONOR', 6: 'ARENA', 1: 'ITEM'}[kind]
        values = [52, kind, identity, 7, character, currency, amount, snapshot, identity, amount, 7, 7]
        if kind == 1:
            values += [character, currency, snapshot]
            guard = statements['CHAR_INS_A52_WALLET_ITEM_SOURCE_SQL'].split('AND HEX(')[1].split(')=HEX(?)')[0]
            observed = query('SELECT ' + guard + ' FROM characters c JOIN character_inventory v ON v.guid=c.guid JOIN item_instance i ON i.guid=v.item WHERE i.guid=' + str(identity))
            assert observed == snapshot, 'Snapshot differs: ' + repr((snapshot, observed))
        sql += 'SELECT ' + literal(label + ':' + str(identity)) + ';'
        sql += prepared(statements['CHAR_INS_A52_WALLET_' + label + '_SOURCE_SQL'], values)
        sql += prepared(statements['CHAR_CLR_A52_WALLET_' + label + '_SOURCE_SQL'], [identity])
        credit[currency] = credit.get(currency, 0) + amount
    operation = 'a5200000000000000000000000000001'
    for currency, amount in sorted(credit.items()):
        sql += prepared(statements['EnsureBalanceSql'], [52, 7, currency])
        sql += prepared(statements['RecordOperationSql'], [52, 7, operation, currency, 0, amount, 0, amount, 52, 7, currency, 0, 0, 0, amount, 1])
        sql += prepared(statements['ApplyOperationSql'], [52, 7, currency, operation])
    sql += 'COMMIT;'
    query('UPDATE item_instance SET count=51 WHERE guid=100;')
    query(sql, False)
    assert query('SELECT COUNT(*) FROM area52_account_wallet_migration;') == '0'
    assert query('SELECT SUM(money) FROM characters WHERE guid IN (1,2);') == '300'
    assert query('SELECT COUNT(*) FROM character_inventory;') == '3'
    query('UPDATE item_instance SET count=50 WHERE guid=100; UPDATE characters SET online=1 WHERE guid=1;')
    query(sql, False)
    assert query('SELECT COUNT(*) FROM area52_account_wallet_legacy_source;') == '0'
    query('UPDATE characters SET online=0 WHERE guid=1;')
    query('UPDATE characters SET online=1 WHERE guid=4;')
    query(sql, False)
    assert query('SELECT COUNT(*) FROM area52_account_wallet_migration;') == '0'
    query('UPDATE characters SET online=0 WHERE guid=4;')
    query(sql)
    assert query('SELECT currency_id,balance FROM area52_account_wallet_balance ORDER BY currency_id;') == '0\t300\n43307\t20\n43308\t30\n975001\t75'
    assert query('SELECT SUM(money),SUM(totalHonorPoints),SUM(arenaPoints) FROM characters WHERE guid IN (1,2);') == '0\t0\t0'
    assert query('SELECT item FROM character_inventory;') == '104'
    assert query('SELECT money FROM characters WHERE guid=3;') == '999'
    assert query('SELECT COUNT(*) FROM mail_items;') == '1'
    assert query('SELECT COUNT(*) FROM auctionhouse;') == '1'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_legacy_source;') == '8'
    query(sql, False)
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE currency_id=975001;') == '75'
    archived = json.loads(query('SELECT CONVERT(source_state USING utf8mb4) FROM area52_account_wallet_legacy_source WHERE source_kind=1 AND source_id=100;'))
    assert archived['item']['text'] == 'é Rune' and archived['inventory']['slot'] == 118
    print('PASS actual-schema migration: inactive ownership, gold/points/bag/bank totals, Essence/mail/auction exclusion, changed-source/online rejection, atomic rollback and exact-once marker')
finally:
    label = subprocess.check_output(['docker', 'inspect', '--format', '{{index .Config.Labels "area52.fixture"}}', name]).decode().strip()
    assert label == 'wallet-migration'
    subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)
