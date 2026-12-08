import unittest
from unittest.mock import patch, MagicMock
from doencaplay import streaming, doctor

class ReadinessTests(unittest.TestCase):
    @patch('doencaplay.streaming.socket.create_connection', return_value=MagicMock())
    def test_occupied_admin_port(self, connect):
        self.assertTrue(streaming.local_host_running())
        connect.assert_called_once_with(('127.0.0.1',47990),timeout=.4)
    @patch('doencaplay.streaming.socket.create_connection', side_effect=OSError)
    def test_closed_admin_port(self, connect):
        self.assertFalse(streaming.local_host_running())
    @patch('doencaplay.streaming.sys.platform','linux')
    @patch('doencaplay.streaming.local_host_running',return_value=True)
    @patch('doencaplay.streaming.external.popen')
    def test_duplicate_host_prevented(self,popen,running):
        with self.assertRaises(RuntimeError):
            streaming.start_host()
        popen.assert_not_called()
    @patch('doencaplay.doctor.os.listdir',side_effect=PermissionError)
    def test_render_nodes_inaccessible(self,listing):
        self.assertFalse(doctor.render_nodes_available())
