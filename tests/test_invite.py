import unittest
from linkplay import invite

class InviteTests(unittest.TestCase):
    def test_round_trip(self):
        code = invite.encode('100.64.1.2', 'Jogo de ação')
        self.assertEqual(invite.decode(code), ('100.64.1.2', 'Jogo de ação'))
    def test_invalid_invites(self):
        for code in ('', 'LP1-***', 'LP1-' + 'a'*800, 'LP1-e30'):
            with self.assertRaises(ValueError):
                invite.decode(code)
    def test_disallow_public_and_option(self):
        for host, app in [('8.8.8.8','Desktop'), ('100.64.1.2','--help')]:
            with self.assertRaises(ValueError):
                invite.encode(host, app)
