import tempfile
import unittest
from pathlib import Path
from doencaplay import private_relay as pr, relay

class PrivateRelayTests(unittest.TestCase):
    def test_room_private_ports_and_matching_visitors(self):
        room,key=pr.new_room()
        self.assertNotEqual((room,key),pr.new_room())
        with tempfile.TemporaryDirectory() as tmp:
            ca=Path(tmp)/'ca.pem'
            ca.write_text('fixture')
            token='z'*43
            host=pr.host_config('relay.example.com',token,ca,room,key)
            guest=pr.guest_config('relay.example.com',token,ca,room,key)
            server=pr.server_config(token,ca,ca)
            self.assertEqual(host['user'],guest['user'])
            self.assertEqual({p['name'] for p in host['proxies']},{p['serverName'] for p in guest['visitors']})
            self.assertEqual({p['bindPort'] for p in guest['visitors']},{p for _,p in relay.PORTS})
            self.assertTrue(all(p['bindAddr']=='127.0.0.1' for p in guest['visitors']))
            self.assertTrue(all('remotePort' not in p for p in host['proxies']))
            self.assertNotIn(47990,{p['bindPort'] for p in guest['visitors']})
            self.assertEqual(server['proxyBindAddr'],'127.0.0.1')
            self.assertTrue(server['transport']['tls']['force'])
            with self.assertRaises(ValueError):
                pr.guest_config('relay.example.com',token,ca,room,key,bind='0.0.0.0')
            with self.assertRaises(ValueError):
                pr.host_config('relay.example.com',token,ca,'bad',key)
