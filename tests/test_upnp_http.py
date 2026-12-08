"""Exercise actual HTTP/SOAP requests against a disposable simulated IGD."""
import http.server
import threading
import unittest
import xml.etree.ElementTree as ET
from unittest.mock import patch
from doencaplay import portmap,relay

def envelope(service,action,fields):
    root=ET.Element('{'+portmap.SOAP+'}Envelope')
    body=ET.SubElement(root,'{'+portmap.SOAP+'}Body')
    node=ET.SubElement(body,'{'+service+'}'+action+'Response')
    for k,v in fields.items(): ET.SubElement(node,k).text=str(v)
    return ET.tostring(root)

class IGD(http.server.BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_POST(self):
        service=portmap.SERVICES[0]
        action=self.headers['SOAPAction'].strip('"').split('#')[1]
        root=ET.fromstring(self.rfile.read(int(self.headers['Content-Length'])))
        args={n.tag:n.text or '' for n in root.iter() if n.tag.startswith('New')}
        key=(args.get('NewProtocol'),args.get('NewExternalPort'))
        fields={}
        status=200
        if action=='GetExternalIPAddress':
            fields={'NewExternalIPAddress':'8.8.8.8'}
        elif action=='GetSpecificPortMappingEntry':
            if key not in self.server.rows:
                fields={'errorCode':714}
                status=500
            else:
                fields=self.server.rows[key]
        elif action=='AddPortMapping':
            self.server.rows[key]={k:v for k,v in args.items() if k in
                ('NewInternalClient','NewInternalPort','NewEnabled','NewPortMappingDescription','NewLeaseDuration')}
        elif action=='DeletePortMapping':
            del self.server.rows[key]
        else:
            status=500
            fields={'errorCode':401}
        data=envelope(service,action,fields)
        self.send_response(status)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)

class UPnPHTTPTests(unittest.TestCase):
    def test_real_soap_roundtrip(self):
        server=http.server.ThreadingHTTPServer(('127.0.0.1',0),IGD)
        server.rows={}
        t=threading.Thread(target=server.serve_forever,daemon=True)
        t.start()
        try:
            with patch.object(portmap,'local_router',side_effect=lambda ip:ip):
                router=portmap.Router(f'http://127.0.0.1:{server.server_port}/control','127.0.0.1','127.0.0.1',portmap.SERVICES[0])
                self.assertEqual(router.external(),'8.8.8.8')
                lease=portmap.Lease(router)
                lease.open()
                try:
                    self.assertEqual(len(server.rows),len(relay.PORTS))
                    self.assertNotIn(('TCP','47990'),server.rows)
                    for proto,port in relay.PORTS:
                        self.assertEqual(router.lookup(proto.upper(),port)[4],600)
                finally:
                    lease.release()
                self.assertFalse(server.rows)
        finally:
            server.shutdown()
            server.server_close()
            t.join()
    def test_xml_entities_rejected(self):
        with self.assertRaises(portmap.MappingError):
            portmap.xml(b'<!DOCTYPE x [<!ENTITY e "a">]><x>&e;</x>')
