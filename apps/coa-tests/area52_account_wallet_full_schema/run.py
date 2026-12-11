from pathlib import Path
import gzip
import hashlib
import json
import os
import subprocess
import tempfile
import time
import uuid

root = Path(__file__).resolve().parents[3]
inputs = Path(os.environ['AREA52_WALLET_FIXTURE_INPUT'])
manifest = json.loads((inputs / 'manifest.json').read_text())
assert manifest['real_character_records'] is False and manifest['auth_exported'] is False
assert {(entry['database'], entry['schema_only']) for entry in manifest['files']} == {
    ('acore_world', False), ('acore_characters', True)}
name = 'area52-wallet-import-' + uuid.uuid4().hex[:12]


def query(database, sql):
    result = subprocess.run(['docker', 'exec', '-i', name, 'mysql', '-uroot', '-N', '-B',
                             '--default-character-set=utf8mb4', database], input=sql.encode(), capture_output=True)
    assert result.returncode == 0, 'Disconnected fixture query failed: ' + result.stderr.decode()[:200]
    return result.stdout.decode().strip()


with tempfile.TemporaryDirectory(prefix='wallet-import-', dir=inputs) as directory:
    subprocess.run(['docker', 'run', '-d', '--name', name, '--network', 'none',
                    '--label', 'area52.fixture=wallet-import', '--memory', '2g',
                    '-v', directory + ':/var/lib/mysql', '-e', 'MYSQL_ALLOW_EMPTY_PASSWORD=yes',
                    'mysql:8.4', '--max-allowed-packet=256M'], check=True, capture_output=True)
    try:
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            result = subprocess.run(['docker', 'exec', name, 'mysql', '-uroot', '-N', '-e',
                                     'SELECT @@skip_networking'], capture_output=True)
            if result.returncode == 0 and result.stdout.strip() == b'0':
                break
            time.sleep(1)
        else:
            raise AssertionError('Disconnected import fixture did not initialize')
        for entry in manifest['files']:
            database = entry['database']
            query('mysql', 'CREATE DATABASE ' + database + ' CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;')
            digest = hashlib.sha256()
            size = 0
            with tempfile.TemporaryFile() as errors:
                process = subprocess.Popen(['docker', 'exec', '-i', name, 'mysql', '-uroot',
                    '--max-allowed-packet=256M', '--default-character-set=utf8mb4', database],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=errors)
                try:
                    with gzip.open(inputs / entry['file'], 'rb') as stream:
                        while chunk := stream.read(1024 * 1024):
                            digest.update(chunk)
                            size += len(chunk)
                            process.stdin.write(chunk)
                    process.stdin.close()
                    assert process.wait(timeout=600) == 0, 'Private fixture import failed'
                except BaseException:
                    process.kill()
                    process.wait()
                    raise
            assert digest.hexdigest() == entry['sha256_uncompressed']
            assert size == entry['uncompressed_bytes']
            print('Imported and hash-verified ' + database, flush=True)
        assert query('acore_characters', 'SELECT COUNT(*) FROM characters;') == '0'
        assert query('acore_characters', 'SELECT COUNT(*) FROM item_instance;') == '0'
        assert query('acore_characters', 'SELECT COUNT(*) FROM mail;') == '0'
        query('acore_characters', (root / 'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
        assert query('acore_world', 'SELECT COUNT(*) FROM item_template WHERE BagFamily & 8192;') == '62'
        ids = query('acore_world', 'SELECT entry FROM item_template WHERE BagFamily & 8192 OR entry IN (97751,1297306) ORDER BY entry;')
        assert len(ids.splitlines()) == 64
        for identity in (975001, 375250, 383080, 383081, 97751, 1297306):
            assert str(identity) in ids.splitlines()
        engines = query('information_schema', "SELECT COUNT(*) FROM tables WHERE table_schema='acore_characters' "
                        "AND table_name LIKE 'area52_account_wallet_%' AND engine='InnoDB';")
        assert engines == '4'
        print('PASS approved complete schema/world import, empty character state, 64 currency/trophy templates, wallet DDL')
    finally:
        label = subprocess.check_output(['docker', 'inspect', '--format', '{{index .Config.Labels "area52.fixture"}}', name]).decode().strip()
        assert label == 'wallet-import'
        subprocess.run(['docker', 'rm', '-f', name], check=True, capture_output=True)
