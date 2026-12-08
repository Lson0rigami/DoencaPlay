import unittest
from unittest.mock import patch
from doencaplay import readiness

class HostChecks(unittest.TestCase):
    @patch('doencaplay.readiness.sys.platform','linux')
    @patch('doencaplay.readiness.os.access',return_value=False)
    @patch('doencaplay.readiness.ctypes.util.find_library',return_value=None)
    @patch('doencaplay.readiness.network.local_addresses',return_value=[])
    def test_missing_prerequisites(self,*mocks):
        result=readiness.host_checks()
        self.assertTrue(result['supported'])
        self.assertTrue(any('PipeWire' in issue for issue in result['issues']))
        self.assertTrue(any('uinput' in issue for issue in result['issues']))
    def test_route_does_not_claim_reachability(self):
        self.assertIsNone(readiness.route_summary('192.168.0.2','8.8.8.8')['reachable'])
