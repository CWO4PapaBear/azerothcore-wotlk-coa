from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import ast
import os
import re
import subprocess
import time
import uuid

root = Path(__file__).resolve().parents[3]
stage = Path(os.environ.get('WALLET_BOUND_RESERVE_STAGE', root))
name = 'area52-bound-reserve-' + uuid.uuid4().hex[:12]

def read_statements(path):
    text = path.read_text()
    return {name: ''.join(ast.literal_eval(part) for part in re.findall(r'"(?:[^"\\]|\\.)*"', value))
        for name, value in re.findall(r'inline constexpr char (\w+)\[\] =\s*(.*?);', text, re.S)}

sql = read_statements(stage / 'src/server/database/Database/Implementation/Area52WalletBoundReserveStatements.h' if stage == root else stage / 'Area52WalletBoundReserveStatements.h')
wallet = read_statements(root / 'src/server/coa/Area52WalletStatements.h')

def query(text, success=True):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B', 'wallet'],
        input=text.encode(), capture_output=True)
    assert (result.returncode == 0) == success, 'Synthetic reserve SQL outcome differs: ' + result.stderr.decode()[:250]
    return result.stdout.decode().strip()

def prepared(statement, values):
    def literal(value):
        return str(value) if isinstance(value, int) else "'" + value + "'"
    return "PREPARE w FROM '" + statement.replace("'", "''") + "'; SET " + ','.join(
        '@p' + str(index) + '=' + literal(value) for index, value in enumerate(values)) + '; EXECUTE w USING ' + ','.join(
        '@p' + str(index) for index in range(len(values))) + '; DEALLOCATE PREPARE w;'

subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'none',
    '--label', 'area52.fixture=account-wallet', '--memory', '1g', '--tmpfs', '/var/lib/mysql:rw,size=512m',
    '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes', '-e', 'MYSQL_DATABASE=wallet', 'mysql:8.4'],
    check=True, capture_output=True)
try:
    deadline = time.monotonic() + 75
    while time.monotonic() < deadline:
        check = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e',
            'SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet" AND @@skip_networking=0'],
            capture_output=True)
        if check.returncode == 0 and check.stdout.strip() == b'1':
            break
        time.sleep(1)
    else:
        raise AssertionError('Disposable reserve database did not become ready')
    query((root / 'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    query('CREATE TABLE account_bazaar_token_reserve (account INT PRIMARY KEY, reserve INT UNSIGNED NOT NULL) ENGINE=InnoDB;')
    query((stage / 'data/sql/updates/pending_db_characters/rev_20261210_01_area52_wallet_bound_reserve.sql' if stage == root else stage / 'rev_20261210_01_area52_wallet_bound_reserve.sql').read_text())
    query('''CREATE TABLE characters (guid INT PRIMARY KEY, account INT, deleteInfos_Account INT) ENGINE=InnoDB;
CREATE TABLE item_instance (guid INT PRIMARY KEY, itemEntry INT, count INT) ENGINE=InnoDB;
CREATE TABLE character_inventory (guid INT, item INT PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE mail (id INT PRIMARY KEY, receiver INT, messageType INT DEFAULT 0, cod INT DEFAULT 0, sender INT DEFAULT 0) ENGINE=InnoDB;
CREATE TABLE mail_items (mail_id INT, item_guid INT PRIMARY KEY) ENGINE=InnoDB;
CREATE TABLE delivery (id INT PRIMARY KEY) ENGINE=InnoDB;
INSERT INTO characters VALUES (1,99,0),(2,0,99),(3,100,99);
INSERT INTO item_instance VALUES (10,975001,40),(11,975001,100),(12,975001,999);
INSERT INTO character_inventory VALUES (2,10),(3,12);
INSERT INTO mail (id,receiver) VALUES (20,2);
INSERT INTO mail_items VALUES (20,11);
INSERT INTO account_bazaar_token_reserve VALUES (99,120);''')
    query('START TRANSACTION;' + prepared(sql['ImportBoundReserveSql'], [52, 99, 99]) + 'COMMIT;')
    assert query(prepared(sql['ReadBoundReserveSql'], [52, 99])) == '120\t0\t140'
    for probe_name,values,indexes in [('ReadBoundReserveSql',[52,99],[2]),
                              ('ReadDeletedCharacterTokensSql',[2,2,99,2,99],[0,1])]:
        select=sql[probe_name]
        for value in values:select=select.replace('?',str(value),1)
        columns=query('CREATE TABLE aggregate_type_probe AS SELECT * FROM ('+select+') AS amounts ('+','.join('value'+str(i) for i in range(3 if probe_name=='ReadBoundReserveSql' else 2))+'); SHOW COLUMNS FROM aggregate_type_probe;').splitlines()
        for index in indexes:
            kind=columns[index].split('\t')[1].lower()
            assert 'char' in kind or 'text' in kind, 'Aggregate must expose exact text, not raw DECIMAL bytes'
        query('DROP TABLE aggregate_type_probe;')

    assert query('SELECT COUNT(*) FROM area52_account_wallet_balance') == '0'
    query('INSERT INTO area52_account_wallet_balance VALUES (52,99,975001,100,0)')
    def operation(identity, debit, credit, before, after, revision, consumed, bound_credit, delivery=True):
        op = identity * 32
        return 'START TRANSACTION;' + prepared(sql['RecordBoundReserveSql'],
            [52, 99, op, before, revision, after, 52, 99, before, revision, consumed, bound_credit, 0, 1, 0, 0]) + prepared(
            sql['ApplyBoundReserveSql'], [52, 99, op]) + prepared(wallet['RecordOperationSql'],
            [52, 99, op, 975001, debit, credit, debit, credit, 52, 99, 975001, revision, debit, debit, credit, 1]) + prepared(
            wallet['ApplyOperationSql'], [52, 99, 975001, op]) + (
            'INSERT INTO delivery VALUES (' + str(int(identity, 16)) + ');' if delivery else
            'INSERT INTO delivery VALUES (NULL);') + 'COMMIT;'
    query(operation('1', 25, 0, 120, 95, 0, 25, 0, False), False)
    assert query('SELECT reserved,revision FROM area52_account_wallet_reserve') == '120\t0'
    assert query('SELECT balance,revision FROM area52_account_wallet_balance') == '100\t0'
    query(operation('1', 25, 0, 120, 95, 0, 25, 0))
    assert query(prepared(sql['ReadBoundReserveReceiptSql'], [52, 99, '1' * 32])) == '120\t0\t95\t25\t0\t0\t1\t0\t0'
    query(operation('1', 25, 0, 95, 70, 1, 25, 0), False)
    query(operation('2', 25, 0, 120, 95, 0, 25, 0), False)
    with ThreadPoolExecutor(max_workers=2) as executor:
        def attempt(identity):
            result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B', 'wallet'],
                input=operation(identity, 25, 0, 95, 70, 1, 25, 0).encode(), capture_output=True)
            return result.returncode == 0
        outcomes = list(executor.map(attempt, ['2', '3']))
    assert sum(outcomes) == 1
    assert query('SELECT reserved,revision FROM area52_account_wallet_reserve') == '70\t2'
    assert query('SELECT balance,revision FROM area52_account_wallet_balance') == '50\t2'
    query(prepared(sql['InsertBoundRefundSql'], [123, 52, 99, '1' * 32, 25]))
    def redeem(identity, expected):
        return prepared(sql['RedeemBoundRefundSql'], [123, 52, 99, identity * 32, 123, 52, 99, expected]) + prepared(
            sql['DeleteBoundRefundSql'], [123, 52, 99, expected])
    query('START TRANSACTION;' + redeem('4', 24) + 'COMMIT;', False)
    refund = operation('4', 0, 25, 70, 95, 2, 0, 25)
    query(refund.replace('START TRANSACTION;', 'START TRANSACTION;' + redeem('4', 25)))
    assert query('SELECT reserved,revision FROM area52_account_wallet_reserve') == '95\t3'
    query('START TRANSACTION;' + redeem('5', 25) + 'COMMIT;', False)
    assert query('SELECT COUNT(*) FROM area52_account_wallet_bound_refund_redemption') == '1'
    query('UPDATE area52_account_wallet_reserve SET reserved=4294967295,revision=0; UPDATE area52_account_wallet_balance SET balance=4294967295,revision=0;')
    query(operation('6', 0, 1, 4294967295, 4294967296, 0, 0, 1))
    assert query('SELECT reserved FROM area52_account_wallet_reserve') == '4294967296'
    query('UPDATE area52_account_wallet_reserve SET reserved=100,revision=0; UPDATE mail SET cod=1,sender=1;')
    assert query(prepared(sql['ReadDeletedCharacterTokensSql'], [2, 2, 99, 2, 99])) == '40\t0'
    query('UPDATE characters SET account=100 WHERE guid=1;')
    assert query(prepared(sql['ReadDeletedCharacterTokensSql'], [2, 2, 99, 2, 99])) == '140\t100'
    query('UPDATE characters SET account=0,deleteInfos_Account=99 WHERE guid=1;')
    assert query(prepared(sql['ReadDeletedCharacterTokensSql'], [2, 2, 99, 2, 99])) == '140\t0'
    query('UPDATE characters SET account=99,deleteInfos_Account=0 WHERE guid=1;')
    def deletion(expected):
        return 'START TRANSACTION;' + prepared(sql['RecordBoundReserveSql'],
            [52, 99, '7' * 32, 100, 0, 60, 52, 99, 100, 0, 40, 0, 3, 1, 40, 0]) + prepared(
            sql['ApplyBoundReserveSql'], [52, 99, '7' * 32]) + '''UPDATE mail SET receiver=1;
DELETE FROM character_inventory WHERE guid=2; DELETE FROM item_instance WHERE guid=10;
DELETE FROM characters WHERE guid=2;''' + prepared(sql['GuardPhysicalAfterSql'],
            [52, 99, '7' * 32, expected, 52, 99, expected]) + 'COMMIT;'
    query(deletion(99), False)
    assert query('SELECT COUNT(*) FROM characters WHERE guid=2') == '1'
    assert query('SELECT reserved FROM area52_account_wallet_reserve') == '100'
    query(deletion(100))
    assert query('SELECT reserved FROM area52_account_wallet_reserve') == '60'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE currency_id=975001') == '4294967296'
    def physical_spend(persist):
        return 'START TRANSACTION;' + prepared(sql['RecordBoundReserveSql'],
            [52,99,'8'*32,60,1,50,52,99,60,1,10,0,0,1,10,0]) + prepared(
            sql['ApplyBoundReserveSql'],[52,99,'8'*32]) + (
            'UPDATE item_instance SET count=90 WHERE guid=11;' if persist else '') + prepared(
            sql['GuardPhysicalAfterSql'],[52,99,'8'*32,90,52,99,90]) + 'COMMIT;'
    query(physical_spend(False),False)
    assert query('SELECT reserved FROM area52_account_wallet_reserve') == '60'
    assert query('SELECT count FROM item_instance WHERE guid=11') == '100'
    query(physical_spend(True))
    assert query('SELECT reserved FROM area52_account_wallet_reserve') == '50'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE currency_id=975001') == '4294967296'
    print('PASS exact staged reserve SQL: migration ownership, no mail credit, atomic rollback, duplicate/stale/concurrent spend, receipt, exact refund and uint64 credit')
finally:
    subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)

