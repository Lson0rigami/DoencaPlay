import unittest
import struct
import ipaddress
from unittest.mock import patch, MagicMock
from doencaplay import pairing,nat

class Tests(unittest.TestCase):
    @patch('doencaplay.pairing.request',return_value={'status':True})
    def test_approve(self,request):
        self.assertTrue(pairing.approve('user','secret','a'*32,'0123','Amigo'))
        request.assert_called_once_with('user','secret','POST',{'pairing_id':'a'*32,'pin':'0123','name':'Amigo'})
    @patch('doencaplay.pairing.request')
    def test_bad_pin(self,request):
        with self.assertRaises(ValueError):
            pairing.approve('u','p','a'*32,'123','Amigo')
        request.assert_not_called()
    @patch('doencaplay.pairing.request',return_value={'pairings':[{'id':'a'*32,'name':'PC','address':'192.168.1.2'},{'id':'bad'}]})
    def test_pending(self,request):
        self.assertEqual(len(pairing.pending('u','p')),1)
    def test_stun(self):
        tx=b'123456789012'
        ip=int(ipaddress.IPv4Address('8.8.8.8'))
        attr=struct.pack('!HHBBHI',0x0020,8,0,1,4321^(nat.COOKIE>>16),ip^nat.COOKIE)
        data=struct.pack('!HHI12s',0x0101,len(attr),nat.COOKIE,tx)+attr
        self.assertEqual(nat.parse_response(data,tx),('8.8.8.8',4321))
        with self.assertRaises(ValueError): nat.parse_response(data,b'x'*12)
        with self.assertRaises(ValueError): nat.parse_response(data[:-1],tx)
    def test_classification(self):
        self.assertIn('CGNAT',nat.classify('8.8.8.8','100.64.1.2'))
        self.assertIn('não verificadas',nat.classify('8.8.8.8','8.8.8.8'))
        self.assertIn('não é possível',nat.classify('8.8.8.8'))
