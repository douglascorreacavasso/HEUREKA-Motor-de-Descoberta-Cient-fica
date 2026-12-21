import tempfile,unittest
from pathlib import Path
from heureka.recovery import sha256
from heureka.updater import verify_installer

class UpdateTests(unittest.TestCase):
    def test_integrity_check_only(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fixture.exe';p.write_bytes(b'test fixture, not executable')
            self.assertTrue(verify_installer(p,sha256(p))['verified'])
            with self.assertRaises(ValueError):verify_installer(p,'0'*64)
            with self.assertRaises(ValueError):verify_installer(p,'bad')

    def test_stage_update_and_preserve_database(self):
        import sqlite3
        from heureka.updater import stage_update
        from heureka.recovery import integrity
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); db=root/'original.sqlite'; p=root/'candidate.exe'
            with sqlite3.connect(db) as c:c.execute('CREATE TABLE test (value INTEGER)');c.execute('INSERT INTO test VALUES (42)')
            c.close(); p.write_bytes(b'fixture installer; never executed'); before=sha256(db)
            info=stage_update(db,p,sha256(p),root/'staged')
            self.assertEqual(sha256(db),before)
            self.assertEqual(sha256(info['installer']),sha256(p))
            integrity(info['snapshot']['path'])
            with self.assertRaises(FileExistsError):stage_update(db,p,sha256(p),root/'staged')
            with self.assertRaises(ValueError):stage_update(db,p,'0'*64,root/'invalid')
            self.assertFalse((root/'invalid').exists())
