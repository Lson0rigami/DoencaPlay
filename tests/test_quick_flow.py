import unittest
from unittest.mock import patch
from doencaplay import streaming

class QuickFlowTests(unittest.TestCase):
    @patch('doencaplay.streaming.engine_command',return_value=['Moonlight.exe'])
    def test_pair_uses_invite_address(self,engine):
        self.assertEqual(streaming.quick_pair_command('192.168.1.2'),['Moonlight.exe','pair','192.168.1.2'])
    @patch('doencaplay.streaming.engine_command',return_value=['Moonlight.exe'])
    def test_stream_safe_defaults(self,engine):
        cmd=streaming.quick_stream_command('8.8.8.8','Desktop',True)
        self.assertEqual(cmd[:4],['Moonlight.exe','stream','8.8.8.8','Desktop'])
        self.assertIn('--multi-controller',cmd)
        self.assertIn('--no-quit-after',cmd)
        self.assertIn('H.264',cmd)
        self.assertIn('4000',cmd)
        with self.assertRaises(ValueError): streaming.quick_pair_command('8.8.8.8')
        with self.assertRaises(ValueError): streaming.quick_stream_command('192.168.1.2','--evil')
