import json
import tempfile
import unittest
from unittest.mock import MagicMock, patch
from doencaplay import routes,invite,hosting,streaming,portmap

class RoutesTests(unittest.TestCase):
    @patch.object(routes.socket, 'socket')
    @patch.object(routes.shutil, 'which', return_value=None)
    def test_kernel_ipv6_without_interface_tool(self, which, socket_factory):
        sock = socket_factory.return_value.__enter__.return_value
        for source, expected in [('2606:4700::10', ('2606:4700::10',)), ('fd00::5', ())]:
            sock.getsockname.return_value = (source, 12345, 0, 0)
            self.assertEqual(routes.global_v6(), expected)
        sock.send.assert_not_called()
        sock.sendto.assert_not_called()

    @patch.object(routes.sys, 'platform', 'linux')
    @patch.object(routes.shutil, 'which', return_value='ip')
    @patch.object(routes.external, 'run')
    @patch.object(routes.socket, 'socket')
    def test_preferred_ipv6_survives_invitation_limit(self, socket_factory, run, which):
        addresses = ['2606:4700::1', '2606:4700::2', '2606:4700::3']
        sock = socket_factory.return_value.__enter__.return_value
        sock.getsockname.return_value = (addresses[2], 12345, 0, 0)
        rows = [dict(local=addr, family='inet6') for addr in addresses]
        run.return_value = MagicMock(returncode=0, stdout=json.dumps([{'addr_info': rows}]))
        self.assertEqual(routes.global_v6(), (addresses[2], addresses[0]))
        rows[2]['deprecated'] = True
        run.return_value.stdout = json.dumps([{'addr_info': rows}])
        self.assertEqual(routes.global_v6(), tuple(addresses[:2]))

    def test_failed_checks_keep_one_real_attempt(self):
        # Two incomplete routes must never be combined into a working route.
        def check(address, direct):
            return {47989: address == '8.8.8.8', 47984: address != '8.8.8.8'}
        with patch.object(routes.network, 'check_host', side_effect=check), patch.object(routes.time, 'sleep'):
            result = routes.select([('8.8.8.8', True), ('2606:4700::1', True)], 'Desktop', False)
        self.assertIsNone(result[0])
        self.assertEqual(sum(result[4].values()), 1)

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
