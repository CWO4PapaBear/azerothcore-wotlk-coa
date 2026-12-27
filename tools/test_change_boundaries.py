import unittest
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path
from unittest.mock import patch
import inherited_sql

from check_change_boundaries import violations


class BoundaryTests(unittest.TestCase):
    def test_pending_migrations_are_allowed(self):
        self.assertEqual(violations(['data/sql/updates/pending_db_world/rev.sql', 'src/server/file.cpp']), [])

    def test_all_other_sql_changes_require_an_explicit_exception(self):
        paths = ['data/sql/base/world.sql', 'data/sql/archive/rev.sql', 'data/sql/updates/db_world/rev.sql',
                 'data/sql/create/create.sql', 'modules/example/data.sql',
                 'data/sql/updates/pending_db_world_fake.sql']
        self.assertEqual(violations(paths), paths)
        self.assertEqual(violations(paths, allow_historical_sql=True), [])


class ImmutablePublishedSqlTests(unittest.TestCase):
    def test_published_sql_requires_exact_commit_and_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'published.sql'
            raw = b'SELECT 1;\n'
            source.write_bytes(raw)
            subprocess.run(['git', 'init', '-q', str(root)], check=True, capture_output=True)
            subprocess.run(['git', '-C', str(root), 'add', 'published.sql'], check=True, capture_output=True)
            subprocess.run(['git', '-C', str(root), '-c', 'user.name=Fixture', '-c',
                            'user.email=fixture@example.invalid', 'commit', '-qm', 'fixture'],
                           check=True, capture_output=True)
            commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD']).decode().strip()
            blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
            manifest = root / 'published.json'
            manifest.write_text(json.dumps({'source_commit': commit, 'files': {'published.sql': blob}}))
            with patch.object(inherited_sql, 'SNAPSHOTS', ((commit, 'published.json'),)):
                self.assertEqual(inherited_sql.preserved_paths(root), {'published.sql'})
                source.write_bytes(b'SELECT 2;\n')
                with self.assertRaisesRegex(ValueError, 'changed'):
                    inherited_sql.preserved_paths(root)
                source.write_bytes(raw)
                manifest.write_text(json.dumps({'source_commit': '0' * 40, 'files': {'published.sql': blob}}))
                with self.assertRaisesRegex(ValueError, 'provenance'):
                    inherited_sql.preserved_paths(root)


if __name__ == '__main__':
    unittest.main()
