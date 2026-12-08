import struct
import unittest
from unittest.mock import patch
from doencaplay import pcp,portmap,relay

def reply(nonce,proto,port,public='8.8.8.8',duration=600):
    return struct.pack('!BBBBII12x',2,0x81,0,0,duration,123)+struct.pack(
        '!12sB3xHH16s',nonce,6 if proto=='tcp' else 17,port,port,pcp.mapped(public))

class FakeRouter:
    public='8.8.8.8'
    def __init__(self):
        self.active={}
        self.fail=None
    def map(self,proto,port,nonce,lifetime):
        if lifetime:
            if (proto,port)==self.fail: raise portmap.MappingError('conflict')
            self.active[proto,port]=nonce
        else:
            assert self.active[proto,port]==nonce
            del self.active[proto,port]
        return lifetime,1

class PCPTests(unittest.TestCase):
    def test_wire_format_and_prefer_failure(self):
        n=b'a'*12
        raw=pcp.packet('192.168.0.2','8.8.8.8','tcp',47989,n,600)
        self.assertEqual(len(raw),64)
        self.assertEqual(raw[:8],b'\x02\x01\x00\x00\x00\x00\x02X')
        self.assertEqual(raw[24:36],n)
        self.assertEqual(raw[-4:],pcp.PREFER_FAILURE)
        self.assertEqual(pcp.response(reply(n,'tcp',47989),'8.8.8.8','tcp',47989,n,600),(600,123))
        for bad in (reply(b'b'*12,'tcp',47989),reply(n,'tcp',47989,'1.1.1.1'),reply(n,'tcp',47989,duration=0xffffffff)):
            with self.assertRaises(portmap.MappingError):
                pcp.response(bad,'8.8.8.8','tcp',47989,n,600)
        with self.assertRaises(ValueError):
            pcp.packet('192.168.0.2','8.8.8.8','tcp',47990,n,600)
    def test_rollback_and_cleanup(self):
        r=FakeRouter()
        lease=pcp.Lease(r)
        lease.open()
        self.assertEqual(set(r.active),set(relay.PORTS))
        lease.release()
        self.assertFalse(r.active)
        r.fail=('udp',47998)
        with self.assertRaises(portmap.MappingError): pcp.Lease(r).open()
        self.assertFalse(r.active)
    def test_discovery_fallback(self):
        data={'local':'192.168.1.10','public':'8.8.8.8'}
        with patch.object(portmap.nat,'probe',return_value=data),patch.object(portmap,'discover',side_effect=portmap.MappingError('unsupported')),patch.object(pcp,'prepare',return_value=('8.8.8.8','lease')) as fallback:
            self.assertEqual(portmap.prepare(),('8.8.8.8','lease'))
            fallback.assert_called_once_with(data)
    def test_no_fallback_on_conflict_or_private_wan(self):
        from unittest.mock import MagicMock
        r=MagicMock()
        r.external.return_value='100.64.1.1'
        with patch.object(portmap.nat,'probe',return_value={'local':'192.168.1.10','public':'8.8.8.8'}),patch.object(portmap,'discover',return_value=r),patch.object(pcp,'prepare') as fallback:
            with self.assertRaises(portmap.MappingError): portmap.prepare()
            fallback.assert_not_called()
