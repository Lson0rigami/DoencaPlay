import tempfile
import unittest
from unittest.mock import patch
from doencaplay import routes,invite,hosting,streaming,portmap

class RoutesTests(unittest.TestCase):
    def test_dual_stack_invite_and_legacy(self):
        v6='2606:4700:4700::1111'
        code=invite.encode_routes(['8.8.8.8',v6])
        self.assertEqual(invite.decode_routes(code),([('8.8.8.8',True),(v6,True)],'Desktop'))
        self.assertEqual(invite.decode_routes(invite.encode('192.168.1.2')),([('192.168.1.2',False)],'Desktop'))
        for bad in ('::1','fe80::1','ff02::1','fd00::1','192.168.1.1'):
            with self.assertRaises(ValueError): invite.encode_routes([bad])
    def test_v6_when_mapping_fails(self):
        with patch.object(routes,'global_v6',return_value=('2606:4700:4700::1111',)),patch.object(portmap,'prepare',side_effect=portmap.MappingError('CGNAT')):
            address,lease,v6,warning=routes.prepare_direct()
            self.assertIsNone(address)
            self.assertIsNone(lease)
            self.assertEqual(len(v6),1)
            self.assertEqual(warning,'CGNAT')
    def test_race_selects_reachable(self):
        with patch.object(routes.network,'check_host',side_effect=lambda a,d:{47989:':' in a,47984:':' in a}):
            result=routes.select([('8.8.8.8',True),('2606:4700:4700::1111',True)],'Desktop',False)
            self.assertEqual(result[:4],('2606:4700:4700::1111','Desktop',True,False))
    def test_dual_stack_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIn('address_family = both',hosting.profile(tmp,dual_stack=True).read_text())
            self.assertIn('address_family = ipv4',hosting.profile(tmp).read_text())
        with patch.object(streaming,'engine_command',return_value=['moonlight']):
            self.assertEqual(streaming.quick_pair_command('2606:4700:4700::1111',True),['moonlight','pair','2606:4700:4700::1111'])
