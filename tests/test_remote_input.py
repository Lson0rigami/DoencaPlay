import tempfile
import unittest
from doencaplay import hosting

class RemoteInput(unittest.TestCase):
    def test_permissions_are_independent_and_reset(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=hosting.profile(tmp,mouse=True)
            self.assertIn('mouse = enabled',path.read_text())
            self.assertIn('keyboard = disabled',path.read_text())
            self.assertIn('controller = enabled',path.read_text())
            path=hosting.profile(tmp,keyboard=True)
            self.assertIn('mouse = disabled',path.read_text())
            self.assertIn('keyboard = enabled',path.read_text())
            path=hosting.profile(tmp)
            self.assertIn('keyboard = disabled',path.read_text())
            self.assertIn('mouse = disabled',path.read_text())
