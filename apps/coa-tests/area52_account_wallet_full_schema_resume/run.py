from pathlib import Path
import gzip
import hashlib
import json
import os
import shutil
import subprocess

root = Path(__file__).resolve().parents[3]
inputs = Path(os.environ['AREA52_WALLET_FIXTURE_INPUT']).resolve()
name = os.environ['AREA52_WALLET_FIXTURE_CONTAINER']
assert name.startswith('area52-wallet-import-')
info = json.loads(subprocess.check_output(['docker', 'inspect', name]))[0]
assert info['Config']['Labels']['area52.fixture'] == 'wallet-import'
assert info['HostConfig']['NetworkMode'] == 'none'
data = Path(next(m['Source'] for m in info['Mounts'] if m['Destination'] == '/var/lib/mysql')).resolve()
assert data.parent == inputs and data.name.startswith('wallet-import-')


def query(database, sql):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B',
                             '--default-character-set=utf8mb4', database], input=sql.encode(), capture_output=True)
    assert result.returncode == 0, 'Disconnected fixture query failed: ' + result.stderr.decode()[:200]
    return result.stdout.decode().strip()


try:
    assert query('information_schema', "SELECT COUNT(*) FROM tables WHERE table_schema='acore_world';") == '430'
    manifest = json.loads((inputs / 'manifest.json').read_text())
    entry = next(e for e in manifest['files'] if e['database'] == 'acore_characters')
    assert entry['schema_only'] and not manifest['real_character_records']
    content = gzip.decompress((inputs / entry['file']).read_bytes())
    assert hashlib.sha256(content).hexdigest() == entry['sha256_uncompressed']
    assert len(content) == entry['uncompressed_bytes']
    query('mysql', 'CREATE DATABASE IF NOT EXISTS acore_characters CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
    query('acore_characters', content.decode())
    for table in ('characters', 'item_instance', 'mail'):
        assert query('acore_characters', 'SELECT COUNT(*) FROM ' + table + ';') == '0'
    query('acore_characters', (root / 'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    assert query('acore_world', 'SELECT COUNT(*) FROM item_template WHERE BagFamily & 8192;') == '62'
    ids = query('acore_world', 'SELECT entry FROM item_template WHERE BagFamily & 8192 OR entry IN (97751,1297306) ORDER BY entry;').splitlines()
    assert len(ids) == 64
    assert all(str(i) in ids for i in (975001,375250,383080,383081,97751,1297306))
    assert query('information_schema', "SELECT COUNT(*) FROM tables WHERE table_schema='acore_characters' "
                 "AND table_name LIKE 'area52_account_wallet_%' AND engine='InnoDB';") == '4'
    print('PASS resumed complete schema/world fixture, no character rows, currency catalog and transactional wallet DDL')
finally:
    subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)
    assert data.parent == inputs and data.name.startswith('wallet-import-')
    shutil.rmtree(data)
    print('Removed the isolated database container and its private disposable data')
