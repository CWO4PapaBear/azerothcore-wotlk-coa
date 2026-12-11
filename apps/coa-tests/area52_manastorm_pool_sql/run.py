from pathlib import Path
import json
import subprocess
import time
import uuid
import os
import hashlib

root = Path(__file__).resolve().parents[3]
data = json.loads((Path(__file__).parent / 'fixture.json').read_text())
name = 'area52-manastorm-sql-' + uuid.uuid4().hex[:12]


def call(args, text=None):
    result = subprocess.run(args, input=text, text=True, capture_output=True)
    if result.returncode:
        print(result.stderr[:1000])
        result.check_returncode()
    return result.stdout


def sql(text):
    return call(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-BN', '--raw',
                 '--default-character-set=utf8mb4'], text)


def literal(value):
    if value is None:
        return 'NULL'
    if isinstance(value, str):
        return 'CONVERT(0x' + value.encode().hex() + ' USING utf8mb4)' if value else "''"
    return str(value)


try:
    call(['docker', 'run', '-d', '--name', name, '--network', 'none', '--memory', '2g',
          '--tmpfs', '/var/lib/mysql:rw,size=1g', '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes', 'mysql:8.0'])
    for attempt in range(60):
        try:
            if sql('SELECT @@skip_networking;').strip() == '0':
                break
            time.sleep(1)
        except subprocess.CalledProcessError:
            time.sleep(1)
    else:
        raise RuntimeError('Disposable SQL fixture did not start')
    setup = ['CREATE DATABASE fixture; USE fixture;']
    tables = ['item_template', 'item_loot_template', 'manastorm_cache_bracket',
              'manastorm_cache_unlock_requirement']
    for table in tables:
        setup.append(data[table + '_schema'].split('\t', 1)[1].strip() + ';')
        columns = data[table + '_columns']
        for row in data[table + '_rows']:
            setup.append('INSERT INTO `' + table + '` (' + ','.join('`' + c + '`' for c in columns)
                         + ') VALUES (' + ','.join(map(literal, row)) + ');')
    sql('\n'.join(setup))

    def snapshot():
        result = {}
        for table in tables:
            columns = data[table + '_columns']
            result[table] = sorted(sql('USE fixture; SELECT JSON_ARRAY('
                + ','.join('`' + c + '`' for c in columns) + ') FROM `' + table + '`;').splitlines())
        return result

    before = snapshot()
    before_hash = hashlib.sha256(sql("USE fixture;"+data["package_query"]).encode()).hexdigest()
    migrations = [root / 'data/sql/updates/pending_db_world' / n for n in [
        '2026_12_07_00_manastorm_level10.sql', '2026_12_07_01_manastorm_reward_pools.sql']]
    package = Path(os.environ['AREA52_MANASTORM_PACKAGE']) if os.environ.get('AREA52_MANASTORM_PACKAGE') else None
    text = (package/'apply.sql').read_text() if package else '\n'.join(p.read_text() for p in migrations)
    sql('USE fixture; START TRANSACTION;\n' + text + '\nCOMMIT;')
    assert sql('USE fixture; SELECT COUNT(*) FROM item_template WHERE entry BETWEEN 1987000 AND 1987031;').strip() == '32'
    assert sql('USE fixture; SELECT COUNT(*) FROM item_loot_template WHERE Entry BETWEEN 1987000 AND 1987031;').strip() == '3735'
    assert sql('USE fixture; SELECT min_value FROM manastorm_cache_bracket WHERE bracket_id=1;').strip() == '10'
    once = snapshot()
    after_hash = hashlib.sha256(sql("USE fixture;"+data["package_query"]).encode()).hexdigest()
    assert sql("USE fixture; SELECT name FROM item_template WHERE entry=97877;").strip()=="Manastorm Cache (10-24)"
    try:
        sql('USE fixture; START TRANSACTION;\n' + text + '\nCOMMIT;')
        raise AssertionError('Collision not rejected')
    except subprocess.CalledProcessError:
        pass
    assert snapshot() == once
    if package:
        sql('USE fixture; START TRANSACTION;'+(package/'rollback.sql').read_text()+'COMMIT;')
    else:
        sql('''USE fixture; START TRANSACTION;
    DELETE FROM item_loot_template WHERE Entry BETWEEN 1987000 AND 1987031;
    DELETE FROM manastorm_cache_unlock_requirement WHERE item_entry BETWEEN 1987000 AND 1987031;
    DELETE FROM manastorm_cache_bracket WHERE bracket_id BETWEEN 2000 AND 2003;
    DELETE FROM item_template WHERE entry BETWEEN 1987000 AND 1987031;
    UPDATE manastorm_cache_bracket SET min_value=11 WHERE bracket_id=1 AND min_value=10;
    UPDATE item_template SET name='Manastorm Cache (11-24)' WHERE entry=97877;
    COMMIT;''')
    assert snapshot() == before
    rollback_hash = hashlib.sha256(sql("USE fixture;"+data["package_query"]).encode()).hexdigest()
    Path('/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/manastorm-ejections-20261207/sql-package-hashes.json').write_text(json.dumps(dict(before=before_hash,after=after_hash,rollback=rollback_hash)))
    print('PASS MySQL: new caches, level10, collision rejection, exact rollback and original-row preservation')
finally:
    subprocess.run(['docker', 'rm', '-f', name], capture_output=True)
