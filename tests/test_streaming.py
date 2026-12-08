import unittest
from unittest.mock import patch
from doencaplay import streaming

class StreamingTests(unittest.TestCase):
    def test_private_addresses(self):
        for address in ('100.64.1.2', '192.168.1.2', '10.0.0.1', '127.0.0.1'):
            self.assertEqual(streaming.private_ip(address), address)
        for address in ('8.8.8.8', '0.0.0.0', 'example.com', '--help', '169.254.1.2'):
            with self.assertRaises(ValueError):
                streaming.private_ip(address)
    @patch('doencaplay.streaming.engine_command', return_value=['moonlight'])
    def test_stream_command(self, engine):
        self.assertEqual(streaming.stream_command('100.64.1.2', 'Super Smash Bros.'),
                         ['moonlight', 'stream', '100.64.1.2', 'Super Smash Bros.'])
        with self.assertRaises(ValueError):
            streaming.stream_command('100.64.1.2', '--help')
    @patch('doencaplay.streaming.subprocess.Popen')
    @patch('doencaplay.streaming.engine_command', return_value=['moonlight'])
    def test_client_launch_no_shell(self, engine, popen):
        streaming.open_client('100.64.1.2')
        popen.assert_called_once_with(['moonlight', 'stream', '100.64.1.2', 'Desktop'], shell=False)
