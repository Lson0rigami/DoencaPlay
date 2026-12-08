import unittest
from unittest.mock import patch
from doencaplay import portmap,relay

class Router:
    source='192.168.1.10'
    def __init__(self):
        self.rows={}
        self.deleted=[]
        self.fail=None
    def lookup(self,p,n): return self.rows.get((p,n))
    def add(self,p,n,label):
        if (p,n)==self.fail: raise portmap.MappingError('fail')
        self.rows[p,n]=(self.source,n,label,True,portmap.LEASE)
    def delete(self,p,n):
        self.deleted.append((p,n))
        del self.rows[p,n]

class PortmapTests(unittest.TestCase):
    def test_host_owns_public_ipv4(self):
        with patch.object(portmap.nat, 'probe', return_value={'local': '8.8.8.8', 'public': '8.8.8.8'}), patch.object(portmap, 'discover') as discover:
            self.assertEqual(portmap.prepare(), ('8.8.8.8', None))
            discover.assert_not_called()

    def test_wan_diagnosis_before_open(self):
        router = Router()
        for wan, reason in [('100.64.5.6', 'CGNAT'), ('192.168.1.2', 'NAT adicional'),
                            ('0.0.0.0', 'desconhecido'), ('', 'Sem IP WAN'), ('invalid', 'inválido')]:
            with self.subTest(wan=wan), patch.object(router, 'external', return_value=wan, create=True), \
                    patch.object(portmap.nat, 'probe', return_value={'local': router.source, 'public': '8.8.8.8'}), \
                    patch.object(portmap, 'discover', return_value=router):
                with self.assertRaisesRegex(portmap.MappingError, reason):
                    portmap.prepare()
                self.assertFalse(router.rows)

    def test_temporary_rules_cleanup(self):
        r=Router()
        lease=portmap.Lease(r)
        lease.open()
        self.assertEqual(set(r.rows),{(p.upper(),n) for p,n in relay.PORTS})
        self.assertNotIn(('TCP',47990),r.rows)
        lease.release()
        self.assertFalse(r.rows)
    def test_conflict_preserved(self):
        r=Router()
        r.rows['UDP',47998]=('192.168.1.99',47998,'foreign',True,0)
        with self.assertRaises(portmap.MappingError): portmap.Lease(r).open()
        self.assertEqual(len(r.rows),1)
        self.assertFalse(r.deleted)
    def test_borrow_and_rollback(self):
        r=Router()
        r.rows['TCP',47984]=(r.source,47984,'existing',True,0)
        r.fail=('UDP',47998)
        with self.assertRaises(portmap.MappingError): portmap.Lease(r).open()
        self.assertEqual(list(r.rows),[('TCP',47984)])
    def test_never_delete_changed_mapping(self):
        r=Router()
        lease=portmap.Lease(r)
        lease.open()
        r.rows['TCP',47984]=('192.168.1.99',47984,'foreign',True,0)
        lease.release()
        self.assertEqual(list(r.rows),[('TCP',47984)])
    def test_cgnat_rejected_before_open(self):
        r=Router()
        r.external=lambda:'100.64.1.1'
        with patch.object(portmap.nat,'probe',return_value={'local':r.source,'public':'8.8.8.8'}),patch.object(portmap,'discover',return_value=r):
            with self.assertRaises(portmap.MappingError): portmap.prepare()
        self.assertFalse(r.rows)
    def test_untrusted_control_url_rejected(self):
        for url in ('http://8.8.8.8/a','http://192.168.1.2/a','file:///etc/passwd','http://user@192.168.1.1/a'):
            with self.assertRaises((ValueError,portmap.MappingError)): portmap.local_url(url,'192.168.1.1')
