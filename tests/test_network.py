import unittest
from unittest.mock import patch, MagicMock
from doencaplay import network, external
import os

class NetworkTests(unittest.TestCase):
    def test_private_filter(self):
        self.assertEqual(network.usable('100.64.1.2'), '100.64.1.2')
        for value in ('8.8.8.8', '127.0.0.1', '', None):
            self.assertIsNone(network.usable(value))
    @patch('doencaplay.network.socket.create_connection')
    def test_probe(self, connect):
        connect.side_effect = [MagicMock(), OSError('timeout')]
        self.assertEqual(network.check_host('100.64.1.2'), {47989: True, 47984: False})
        connect.assert_called_with(('100.64.1.2', 47984), timeout=1.5)
    @patch('doencaplay.network.socket.create_connection')
    def test_public_rejected(self, connect):
        with self.assertRaises(ValueError):
            network.check_host('8.8.8.8')
        connect.assert_not_called()
    @patch('doencaplay.external.sys.platform','linux')
    @patch('doencaplay.external.sys.frozen',True,create=True)
    def test_frozen_environment(self):
        with patch.dict(os.environ,{'LD_LIBRARY_PATH':'bundled','LD_LIBRARY_PATH_ORIG':'system'},clear=True):
            self.assertEqual(external.environment()['LD_LIBRARY_PATH'],'system')
            self.assertEqual(os.environ['LD_LIBRARY_PATH'],'bundled')
        with patch.dict(os.environ,{'LD_LIBRARY_PATH':'bundled'},clear=True):
            self.assertNotIn('LD_LIBRARY_PATH',external.environment())
