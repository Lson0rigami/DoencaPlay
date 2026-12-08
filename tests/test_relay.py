import json
import tempfile
import unittest
from pathlib import Path
from doencaplay import relay

class RelayTests(unittest.TestCase):
    def test_only_streaming_ports(self):
        with tempfile.TemporaryDirectory() as tmp:
            cert=Path(tmp)/'ca.pem'
            cert.write_text('fixture')
            cfg=relay.client_config('relay.example.com','a'*43,cert)
            self.assertEqual({(p['type'],p['remotePort']) for p in cfg['proxies']},set(relay.PORTS))
            self.assertTrue(all(p['localIP']=='127.0.0.1' and p['localPort']==p['remotePort'] for p in cfg['proxies']))
            self.assertNotIn(47990,{p['remotePort'] for p in cfg['proxies']})
            self.assertTrue(cfg['transport']['tls']['enable'])
            self.assertEqual(cfg['transport']['tls']['serverName'],'relay.example.com')
            self.assertEqual(cfg['transport']['tls']['trustedCaFile'],str(cert.resolve()))
            server=relay.server_config('a'*43,cert,cert)
            self.assertTrue(server['transport']['tls']['force'])
            self.assertEqual({p['single'] for p in server['allowPorts']},{p for _,p in relay.PORTS})
            self.assertNotIn('webServer',server)
            path=relay.write_config(Path(tmp)/'private'/'config.json',cfg)
            self.assertEqual(json.loads(path.read_text()),cfg)
    def test_reject_bad_tokens_and_endpoints(self):
        for token in ('weak','a'*42,'a'*43+'!'):
            with self.assertRaises(ValueError): relay.validate_token(token)
        for host in ('https://example.com','x;whoami','example.com:7000',''):
            with self.assertRaises(ValueError): relay.endpoint(host)
