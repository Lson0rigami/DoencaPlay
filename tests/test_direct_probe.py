import unittest
from unittest.mock import patch, MagicMock
from doencaplay import network

class DirectProbeTests(unittest.TestCase):
    @patch('doencaplay.network.socket.create_connection',return_value=MagicMock())
    def test_explicit_direct(self,connect):
        self.assertEqual(network.check_host('8.8.8.8',True),{47989:True,47984:True})
        self.assertEqual(connect.call_count,2)
    @patch('doencaplay.network.socket.create_connection')
    def test_private_as_direct_denied(self,connect):
        with self.assertRaises(ValueError):
            network.check_host('100.64.1.2',True)
        connect.assert_not_called()
