import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch,MagicMock
from doencaplay import pairing,hosting

class HostSecurity(unittest.TestCase):
    @patch('doencaplay.pairing.http.client.HTTPSConnection')
    @patch('doencaplay.pairing.ssl.PEM_cert_to_DER_cert',return_value=b'expected')
    @patch('doencaplay.pairing.components.root')
    def test_certificate_mismatch_never_sends_password(self,root,der,https):
        with tempfile.TemporaryDirectory() as tmp:
            root.return_value=Path(tmp)/'components'
            cert=Path(tmp)/'host'/'credentials'/'cacert.pem'
            cert.parent.mkdir(parents=True)
            cert.write_text('fake PEM')
            conn=https.return_value
            conn.sock.getpeercert.return_value=b'wrong'
            with self.assertRaises(ValueError):
                pairing.clients('admin','secret')
            conn.request.assert_not_called()
            conn.close.assert_called_once()
    @patch('doencaplay.hosting.components.root')
    def test_loader_message(self,root):
        with tempfile.TemporaryDirectory() as tmp:
            root.return_value=Path(tmp)/'components'
            log=Path(tmp)/'host'/'startup.log'
            log.parent.mkdir()
            log.write_text('sunshine: error while loading shared libraries: libOpenGL.so.0: cannot open shared object file: No such file or directory')
            self.assertIn('libOpenGL.so.0',hosting.startup_problem(127))
            self.assertNotIn('No such file',hosting.startup_problem(127))
