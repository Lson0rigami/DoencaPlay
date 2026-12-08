import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from doencaplay import hosting, invite

class HostingTests(unittest.TestCase):
    def test_secure_profile_and_preservation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'sunshine.conf'
            path.write_text('upnp = enabled\nwan_encryption_mode = 0\nencoder = vaapi\n')
            hosting.profile(tmp)
            result = path.read_text()
            for key,value in hosting.REQUIRED.items():
                self.assertIn(f'{key} = {value}',result)
                self.assertEqual(sum(line.split('=',1)[0].strip()==key for line in result.splitlines()),1)
            self.assertIn('encoder = vaapi',result)
            self.assertNotIn('upnp = enabled',result)
    def test_direct_invite(self):
        self.assertEqual(invite.decode_any(invite.encode_direct('8.8.8.8','Desktop')),('8.8.8.8','Desktop',True))
        self.assertEqual(invite.decode_any(invite.encode('100.64.1.2')),('100.64.1.2','Desktop',False))
        for ip in ('100.64.1.2','192.168.1.1','127.0.0.1','224.0.0.1','192.0.2.1'):
            with self.assertRaises(ValueError):
                invite.encode_direct(ip)
    @patch('doencaplay.hosting.sys.platform','linux')
    @patch('doencaplay.hosting.streaming.local_host_running',return_value=True)
    @patch('doencaplay.hosting.external.popen')
    def test_existing_host_not_replaced(self,popen,active):
        with self.assertRaises(RuntimeError): hosting.start()
        popen.assert_not_called()
    @patch('doencaplay.hosting.streaming.engine_command',return_value=['moonlight'])
    def test_direct_command(self,engine):
        self.assertEqual(hosting.client_command('8.8.8.8','Desktop'),['moonlight','stream','8.8.8.8','Desktop'])
