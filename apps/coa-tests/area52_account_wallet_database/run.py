from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
import time
import uuid
import tempfile
import ast
import gzip
import re

root = Path(__file__).resolve().parents[3]
name = 'area52-wallet-fixture-' + uuid.uuid4().hex[:12]


def query(sql, success=True):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B', 'wallet'],
                            input=sql.encode(), capture_output=True)
    assert (result.returncode == 0) == success, 'Unexpected synthetic database query result: ' + result.stderr.decode()[:350]
    return result.stdout.decode().strip()


subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'none',
                '--label', 'area52.fixture=account-wallet', '--memory', '1g',
                '--tmpfs', '/var/lib/mysql:rw,size=512m',
                '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes', '-e', 'MYSQL_DATABASE=wallet',
                'mysql:8.4'], check=True, capture_output=True)
try:
    deadline = time.monotonic() + 75
    while time.monotonic() < deadline:
        result = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e',
                                 'SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet" AND @@skip_networking=0'],
                                capture_output=True)
        if result.returncode == 0 and result.stdout.strip() == b'1':
            break
        time.sleep(1)
    else:
        raise AssertionError('Synthetic database did not become ready')
    schema = (root / 'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text()
    query(schema)
    query(schema)
    with tempfile.TemporaryDirectory() as directory:
        binary = Path(directory) / 'statements'
        source = root / 'apps/coa-tests/area52_account_wallet/statements.cpp'
        subprocess.run(['c++', '-std=c++20', '-I', str(root / 'src/server/coa'),
                        str(source), '-o', str(binary)], check=True)
        statements = subprocess.check_output([str(binary)]).decode().splitlines()

    def prepared(index, values):
        sql = statements[index].replace("'", "''")
        assignments = ','.join('@p' + str(i) + '=' + str(value) for i, value in enumerate(values))
        parameters = ','.join('@p' + str(i) for i in range(len(values)))
        return "PREPARE w FROM '" + sql + "'; SET " + assignments + '; EXECUTE w USING ' + parameters + '; DEALLOCATE PREPARE w;'

    def purchase(operation, debit, credit=0, revision=0, delivery=True):
        identity = "'" + operation * 32 + "'"
        return ('START TRANSACTION;' + prepared(0, [52, 99, 975001]) +
                prepared(1, [52, 99, identity, 975001, debit, credit, debit, credit,
                             52, 99, 975001, revision, debit, debit, credit, 1]) +
                prepared(2, [52, 99, 975001, identity]) +
                ('INSERT INTO delivery VALUES (' + str(int(operation, 16)) + ');' if delivery else
                 'INSERT INTO delivery VALUES (NULL);') + 'COMMIT;')

    query('CREATE TABLE delivery (id INT NOT NULL PRIMARY KEY) ENGINE=InnoDB;')
    query('INSERT INTO area52_account_wallet_balance VALUES (52,99,975001,100,0);')
    query(purchase('1', 25, delivery=False), False)
    assert query('SELECT balance,revision FROM area52_account_wallet_balance WHERE account_id=99;') == '100\t0'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation WHERE account_id=99;') == '0'
    query(purchase('1', 101), False)
    query(purchase('1', 25))
    assert query('SELECT balance,revision FROM area52_account_wallet_balance WHERE account_id=99;') == '75\t1'
    query(purchase('1', 25, revision=1), False)
    query(purchase('2', 25, revision=0), False)
    assert query('SELECT COUNT(*) FROM delivery;') == '1'
    with ThreadPoolExecutor(max_workers=2) as executor:
        attempts = [purchase('2', 50, revision=1), purchase('3', 50, revision=1)]
        def attempt(sql):
            return subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B', 'wallet'],
                                  input=sql.encode(), capture_output=True).returncode == 0
        results = list(executor.map(attempt, attempts))
    assert sum(results) == 1
    assert query('SELECT balance,revision FROM area52_account_wallet_balance WHERE account_id=99;') == '25\t2'
    assert query('SELECT COUNT(*) FROM delivery;') == '2'
    query(purchase('4', 0, 18446744073709551615, revision=2), False)
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=99;') == '25'
    query('INSERT INTO area52_account_wallet_balance VALUES (52,7,0,18446744073709551615,0);')
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE realm_id=52 AND account_id=7;') == '18446744073709551615'
    query('UPDATE area52_account_wallet_balance SET balance=balance+1 WHERE account_id=7;', False)
    query('UPDATE area52_account_wallet_balance SET balance=-1 WHERE account_id=7;', False)
    query('INSERT INTO area52_account_wallet_balance VALUES (53,7,0,19,0),(52,8,0,20,0),(52,7,975001,100,0);')
    debit = 'UPDATE area52_account_wallet_balance SET balance=balance-75,revision=revision+1 WHERE realm_id=52 AND account_id=7 AND currency_id=975001 AND balance>=75; SELECT ROW_COUNT();'
    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(query, [debit, debit]))
    assert sorted(results) == ['0', '1']
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE realm_id=52 AND account_id=7 AND currency_id=975001;') == '25'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE realm_id=53 AND account_id=7;') == '19'
    query('START TRANSACTION; INSERT INTO area52_account_wallet_migration VALUES (52,7,1,1); UPDATE area52_account_wallet_balance SET balance=1 WHERE realm_id=52 AND account_id=7; ROLLBACK;')
    assert query('SELECT COUNT(*) FROM area52_account_wallet_migration;') == '0'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE realm_id=52 AND account_id=7 AND currency_id=0;') == '18446744073709551615'
    query('INSERT INTO area52_account_wallet_migration VALUES (52,7,1,1);')
    query('INSERT INTO area52_account_wallet_migration VALUES (52,7,1,2);', False)
    query('INSERT INTO area52_account_wallet_operation VALUES (52,7,UNHEX(REPEAT("01",16)),975001,5,0,20,1);')
    query('INSERT INTO area52_account_wallet_operation VALUES (52,7,UNHEX(REPEAT("01",16)),975001,5,0,15,2);', False)
    query('INSERT INTO area52_account_wallet_balance VALUES (52,800,0,100,0),(52,801,0,20,0);')

    def transfer(identity, amount, sender_revision=0, receiver_revision=0, delivery=True):
        operation = "'" + identity * 32 + "'"
        sql = 'START TRANSACTION;'
        for account, debit, credit, revision in ((800, amount, 0, sender_revision), (801, 0, amount, receiver_revision)):
            sql += prepared(0, [52, account, 0])
            sql += prepared(1, [52, account, operation, 0, debit, credit, debit, credit,
                52, account, 0, revision, debit, debit, credit, 1])
            sql += prepared(2, [52, account, 0, operation])
        if not delivery:
            sql += 'INSERT INTO delivery VALUES(NULL);'
        return sql + 'COMMIT;'

    query(transfer('c', 25, delivery=False), False)
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id IN (800,801) ORDER BY account_id;') == '100\n20'
    query(transfer('c', 101), False)
    query('UPDATE area52_account_wallet_balance SET balance=18446744073709551615 WHERE account_id=801;')
    query(transfer('c', 25), False)
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=800;') == '100'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation WHERE account_id IN (800,801);') == '0'
    query('UPDATE area52_account_wallet_balance SET balance=20 WHERE account_id=801;')
    query(transfer('c', 25))
    assert query('SELECT balance,revision FROM area52_account_wallet_balance WHERE account_id IN (800,801) ORDER BY account_id;') == '75\t1\n45\t1'
    query(transfer('c', 25, 1, 1), False)
    query(transfer('d', 25, 1, 0), False)
    assert query('SELECT SUM(balance) FROM area52_account_wallet_balance WHERE account_id IN (800,801);') == '120'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation WHERE account_id IN (800,801);') == '2'
    export = Path('/home/dml/builds/area52-account-wallet-private-fixture-20261210/acore_characters-schema.sql.gz')
    with gzip.open(export, 'rt') as stream:
        character_schema = stream.read()
    mail_schema = re.search(r'CREATE TABLE `mail` \(.*?;\n', character_schema, re.S)
    assert mail_schema
    query(mail_schema[0])
    native_statements = (root / 'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()

    def native_sql(identifier):
        block = re.search(r'PrepareStatement\(' + identifier + r',\s*(.*?)CONNECTION_ASYNC\)', native_statements, re.S)
        assert block
        return ''.join(ast.literal_eval(part) for part in re.findall(r'"(?:[^"\\]|\\.)*"', block[1]))

    claim_sql = native_sql('CHAR_UPD_A52_WALLET_MAIL_MONEY')
    native_mail = (root / 'src/server/coa/Area52WalletMail.cpp').read_text()
    claim_guard = ast.literal_eval(re.search(r'transaction->Append\(("INSERT INTO area52_wallet_mail_guard[^\n]+")\);', native_mail)[1])
    query('INSERT INTO mail (id,receiver,money,deliver_time,expire_time) VALUES (123,9,10,0,4294967295);')
    query('INSERT INTO area52_account_wallet_balance VALUES (52,777,0,100,0);')

    def mail_claim(identity, receiver=9, amount=10, revision=0, delivery=True):
        operation = "'" + identity * 32 + "'"
        return ("PREPARE c FROM '" + claim_sql + "';"
                "SET @mail=123,@owner=" + str(receiver) + ',@money=' + str(amount) + ';'
                'START TRANSACTION; CREATE TEMPORARY TABLE area52_wallet_mail_guard '
                '(ok TINYINT NOT NULL CHECK(ok=1)) ENGINE=InnoDB; EXECUTE c USING @mail,@owner,@money;' + claim_guard + ';' +
                prepared(0, [52, 777, 0]) +
                prepared(1, [52, 777, operation, 0, 0, amount, 0, amount, 52, 777, 0, revision, 0, 0, amount, 1]) +
                prepared(2, [52, 777, 0, operation]) +
                ('' if delivery else 'INSERT INTO delivery VALUES(NULL);') + 'COMMIT;')

    query(mail_claim('a', receiver=8), False)
    query(mail_claim('a', amount=11), False)
    query(mail_claim('a', delivery=False), False)
    assert query('SELECT money FROM mail WHERE id=123;') == '10'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=777;') == '100'
    query(mail_claim('a'))
    assert query('SELECT money FROM mail WHERE id=123;') == '0'
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=777;') == '110'
    query(mail_claim('b', revision=1), False)
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation WHERE account_id=777;') == '1'
    query('UPDATE mail SET money=10,deliver_time=4294967295 WHERE id=123;')
    query(mail_claim('b', revision=1), False)
    query('UPDATE mail SET deliver_time=0,expire_time=1 WHERE id=123;')
    query(mail_claim('b', revision=1), False)
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=777;') == '110'

    for table in ('mail_items', 'item_instance'):
        definition = re.search(r'CREATE TABLE `' + table + r'` \(.*?;\n', character_schema, re.S)
        assert definition
        query(definition[0])
    attachment = (root / 'src/server/coa/Area52WalletMailItem.cpp').read_text()
    raw = []
    for block in re.findall(r'transaction->Append\(((?:"(?:[^"\\]|\\.)*"\s*)+)(?:,.*?)?\);', attachment, re.S):
        raw.append(''.join(ast.literal_eval(part) for part in re.findall(r'"(?:[^"\\]|\\.)*"', block)))
    assert len(raw) == 10, raw
    query('INSERT INTO mail (id,receiver,cod,has_items,deliver_time,expire_time) VALUES (124,9,15,1,0,4294967295);')
    query('INSERT INTO mail_items (mail_id,item_guid,receiver) VALUES (124,991,9),(124,992,9);')
    query('INSERT INTO item_instance (guid,itemEntry,count,enchantments) VALUES (991,975001,5,CHAR(32)),(992,975001,6,CHAR(32));')
    query('INSERT INTO area52_account_wallet_balance VALUES (52,778,0,100,0),(52,778,975001,10,0);')

    def attachment_claim(identity, guid=991, owner=9, cod=15, count=5, revision=0, token_revision=0, delivery=True):
        sql = 'START TRANSACTION;' + raw[0] + ';' + raw[1] + ';'
        sql += raw[2].format(cod,124,owner) + ';' + raw[3] + ';'
        sql += raw[4].format(124,guid,owner) + ';' + raw[5] + ';'
        sql += raw[6].format(124,124,owner) + ';'
        sql += raw[7].format(guid,975001,count) + ';' + raw[8] + ';'
        operation = "'" + identity * 32 + "'"
        for currency,debit,credit,version in ((0,cod,0,revision),(975001,0,count,token_revision)):
            if not debit and not credit:
                continue
            sql += prepared(0,[52,778,currency])
            sql += prepared(1,[52,778,operation,currency,debit,credit,debit,credit,
                52,778,currency,version,debit,debit,credit,1])
            sql += prepared(2,[52,778,currency,operation])
        sql += raw[9] + ';'
        if not delivery:
            sql += 'INSERT INTO delivery VALUES(NULL);'
        return sql + 'COMMIT;'

    for kwargs in ({'owner':8},{'cod':14},{'count':6},{'delivery':False}):
        query(attachment_claim('e',**kwargs),False)
        assert query('SELECT cod,has_items FROM mail WHERE id=124') == '15\t1'
        assert query('SELECT COUNT(*) FROM mail_items WHERE mail_id=124') == '2'
        assert query('SELECT COUNT(*) FROM item_instance WHERE guid IN (991,992)') == '2'
        assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=778 ORDER BY currency_id') == '100\n10'
    query('UPDATE mail SET deliver_time=4294967295 WHERE id=124')
    query(attachment_claim('e'),False)
    query('UPDATE mail SET deliver_time=0,expire_time=1 WHERE id=124')
    query(attachment_claim('e'),False)
    query('UPDATE mail SET expire_time=4294967295 WHERE id=124')
    query(attachment_claim('e'))
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=778 ORDER BY currency_id') == '85\n15'
    assert query('SELECT cod,has_items FROM mail WHERE id=124') == '0\t1'
    assert query('SELECT COUNT(*) FROM item_instance WHERE guid=991') == '0'
    query(attachment_claim('f',revision=1,token_revision=1),False)
    query(attachment_claim('f',guid=992,cod=0,count=6,revision=1,token_revision=1))
    assert query('SELECT balance FROM area52_account_wallet_balance WHERE account_id=778 ORDER BY currency_id') == '85\n21'
    assert query('SELECT cod,has_items FROM mail WHERE id=124') == '0\t0'
    assert query('SELECT COUNT(*) FROM mail_items WHERE mail_id=124') == '0'
    assert query('SELECT COUNT(*) FROM item_instance WHERE guid IN (991,992)') == '0'
    print('PASS native attachment SQL: ownership, expiry, COD once per mail, escrow consumption, duplicate rejection and rollback')
    print('PASS MySQL wallet and native mail claim: unsigned64, concurrent debits, guarded claim, no duplicate credit, full rollback')
finally:
    label = subprocess.check_output(['docker', 'inspect', '--format', '{{index .Config.Labels "area52.fixture"}}', name]).decode().strip()
    assert label == 'account-wallet'
    subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)
