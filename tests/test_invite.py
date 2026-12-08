import unittest
from doencaplay import invite

class InviteTests(unittest.TestCase):
    def test_round_trip(self):
        code = invite.encode('100.64.1.2', 'Jogo de ação')
        self.assertEqual(invite.decode(code), ('100.64.1.2', 'Jogo de ação'))
    def test_legacy_invite(self):
        code = invite.encode('100.64.1.2')
        self.assertTrue(code.startswith('DP1-'))
        self.assertEqual(invite.decode('LP1-' + code[4:]), ('100.64.1.2', 'Desktop'))
    def test_invalid_invites(self):
        for code in ('', 'DP1-***', 'DP1-' + 'a'*800, 'DP1-e30'):
            with self.assertRaises(ValueError):
                invite.decode(code)
    def test_disallow_public_and_option(self):
        for host, app in [('8.8.8.8','Desktop'), ('100.64.1.2','--help')]:
            with self.assertRaises(ValueError):
                invite.encode(host, app)
