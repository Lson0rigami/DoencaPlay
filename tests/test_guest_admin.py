import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch
from doencaplay import pairing,hosting

class Tests(unittest.TestCase):
    @patch('doencaplay.pairing.request',return_value={'status':True})
    def test_create_first_admin(self,request):
        self.assertTrue(pairing.setup_admin('admin','strong-password-123'))
        self.assertTrue(request.call_args.kwargs['initial'])
        self.assertEqual(request.call_args.kwargs['path'],'/api/password')
        self.assertEqual(request.call_args.args[3]['currentPassword'],'')
    @patch('doencaplay.pairing.request')
    def test_no_weak_password(self,request):
        with self.assertRaises(ValueError): pairing.setup_admin('admin','123')
        request.assert_not_called()
    @patch('doencaplay.pairing.request',return_value={'status':True,'named_certs':[{'uuid':'abc-123','name':'Friend','enabled':True},{'uuid':'bad/uuid'}]})
    def test_guest_list(self,request):
        self.assertEqual(pairing.clients('u','p'),[{'uuid':'abc-123','name':'Friend','enabled':True}])
    @patch('doencaplay.pairing.request',return_value={'status':True})
    def test_revoke(self,request):
        self.assertTrue(pairing.revoke('u','p','abc-123'))
        request.assert_called_once_with('u','p','POST',{'uuid':'abc-123'},path='/api/clients/unpair')
    def test_default_desktop_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            hosting.profile(tmp)
            path=Path(tmp)/'apps.json'
            self.assertEqual(json.loads(path.read_text())['apps'][0]['name'],'Desktop')
            path.write_text('{"apps":[]}')
            hosting.profile(tmp)
            self.assertEqual(path.read_text(),'{"apps":[]}')
