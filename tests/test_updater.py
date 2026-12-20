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
