"""Conservative, opt-in UPnP IGD leases for the managed Sunshine host.

Only use the interface chosen by STUN. No redirects, proxies, permanent
leases or administration port. A router is not an authenticated endpoint.
"""
import http.client
import ipaddress
import secrets
import socket
import threading
import time
from urllib.parse import urlsplit, urljoin
import xml.etree.ElementTree as ET
from . import hosting, nat, relay

LEASE=600
MAX_XML=256*1024
SERVICES=tuple('urn:schemas-upnp-org:service:'+s for s in
               ('WANIPConnection:2','WANIPConnection:1','WANPPPConnection:1'))
SOAP='http://schemas.xmlsoap.org/soap/envelope/'

class MappingError(RuntimeError):
    pass

def local_router(ip):
    address=ipaddress.IPv4Address(ip)
    if not any(address in ipaddress.IPv4Network(n) for n in
               ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16','100.64.0.0/10')):
        raise MappingError('Roteador UPnP não está em uma faixa local permitida.')
    return str(address)

def local_url(url,peer):
    parts=urlsplit(url)
    if parts.scheme!='http' or parts.hostname!=local_router(peer) or parts.username or parts.password or parts.fragment:
        raise MappingError('Endereço de controle UPnP não pertence ao roteador descoberto.')
    if not 0<(parts.port or 80)<65536:
        raise MappingError('Porta UPnP inválida.')
    return parts

def xml(data):
    if len(data)>MAX_XML or b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise MappingError('XML UPnP inseguro ou muito grande.')
    return ET.fromstring(data)

def request(url,peer,source,method='GET',body=None,headers=None):
    p=local_url(url,peer)
    conn=http.client.HTTPConnection(peer,p.port or 80,timeout=3,source_address=(source,0))
    try:
        conn.request(method,p.path or '/' if not p.query else (p.path or '/')+'?'+p.query,body=body,headers=headers or {})
        response=conn.getresponse()
        data=response.read(MAX_XML+1)
        if len(data)>MAX_XML:
            raise MappingError('Resposta UPnP muito grande.')
        return response.status,data
    finally:
        conn.close()

def tag(node,name):
    return next((x.text or '' for x in node.iter() if x.tag.rsplit('}',1)[-1]==name),'')

class Router:
    def __init__(self,url,peer,source,service):
        local_url(url,peer)
        self.url,self.peer,self.source,self.service=url,peer,source,service

    def call(self,action,**args):
        envelope=ET.Element('{'+SOAP+'}Envelope')
        body=ET.SubElement(envelope,'{'+SOAP+'}Body')
        method=ET.SubElement(body,'{'+self.service+'}'+action)
        for key,value in args.items():
            ET.SubElement(method,key).text=str(value)
        status,data=request(self.url,self.peer,self.source,'POST',ET.tostring(envelope,encoding='utf-8'),
             {'Content-Type':'text/xml; charset=utf-8','SOAPAction':f'"{self.service}#{action}"'})
        node=xml(data)
        if status!=200 or tag(node,'Fault') or tag(node,'errorCode'):
            if action=='GetSpecificPortMappingEntry' and tag(node,'errorCode')=='714':
                return None
            raise MappingError(f'Roteador recusou {action} (UPnP {tag(node,"errorCode") or status}).')
        return node

    def external(self):
        return tag(self.call('GetExternalIPAddress'),'NewExternalIPAddress')

    def lookup(self,proto,port):
        node=self.call('GetSpecificPortMappingEntry',NewRemoteHost='',NewExternalPort=port,NewProtocol=proto)
        if node is None:
            return None
        return (tag(node,'NewInternalClient'),int(tag(node,'NewInternalPort')),
                tag(node,'NewPortMappingDescription'),tag(node,'NewEnabled') in ('1','true'),
                int(tag(node,'NewLeaseDuration') or 0))

    def add(self,proto,port,description):
        self.call('AddPortMapping',NewRemoteHost='',NewExternalPort=port,NewProtocol=proto,
                  NewInternalPort=port,NewInternalClient=self.source,NewEnabled=1,
                  NewPortMappingDescription=description,NewLeaseDuration=LEASE)

    def delete(self,proto,port):
        self.call('DeletePortMapping',NewRemoteHost='',NewExternalPort=port,NewProtocol=proto)

def discover(source):
    source=local_router(source)
    msg=('M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\n'
         'MAN: "ssdp:discover"\r\nMX: 2\r\nST: urn:schemas-upnp-org:device:InternetGatewayDevice:1\r\n\r\n').encode()
    found=[]
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind((source,0))
        sock.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_IF,socket.inet_aton(source))
        sock.setsockopt(socket.IPPROTO_IP,socket.IP_MULTICAST_TTL,1)
        sock.sendto(msg,('239.255.255.250',1900))
        end=time.monotonic()+3
        while time.monotonic()<end and len(found)<8:
            sock.settimeout(max(.05,end-time.monotonic()))
            try:
                raw,addr=sock.recvfrom(8192)
            except socket.timeout:
                break
            headers=dict((k.strip().lower(),v.strip()) for line in raw.decode('ascii',errors='ignore').splitlines()
                         if ':' in line for k,v in [line.split(':',1)])
            url=headers.get('location','')
            try:
                local_url(url,addr[0])
            except (ValueError,MappingError):
                continue
            if (url,addr[0]) not in found:
                found.append((url,addr[0]))
    for url,peer in found:
        try:
            status,data=request(url,peer,source)
            if status!=200:
                continue
            node=xml(data)
            base=tag(node,'URLBase') or url
            for service in SERVICES:
                for item in node.iter():
                    if item.tag.rsplit('}',1)[-1]=='service' and tag(item,'serviceType')==service:
                        control=urljoin(base,tag(item,'controlURL'))
                        return Router(control,peer,source,service)
        except (OSError,ValueError,ET.ParseError,MappingError,http.client.HTTPException):
            continue
    raise MappingError('Nenhum roteador UPnP compatível encontrado nesta rede.')

class Lease:
    method='UPnP'
    def __init__(self,router):
        self.router=router
        self.label='Doencaplay-'+secrets.token_hex(8)
        self.owned=[]
        self.borrowed=[]
        self.stop=threading.Event()
        self.error=None
        self.thread=None

    def owns(self,row,port):
        return row is not None and row[:4]==(self.router.source,port,self.label,True)

    def open(self):
        try:
            # Check all ports before adding any. Existing matching mappings are
            # borrowed, never modified/deleted. Conflicts abort the whole set.
            missing=[]
            for proto,port in relay.PORTS:
                proto=proto.upper()
                row=self.router.lookup(proto,port)
                if row is None:
                    missing.append((proto,port))
                elif row[0]!=self.router.source or row[1]!=port or not row[3]:
                    raise MappingError(f'Porta {port}/{proto} já pertence a outra regra.')
                elif row[4]!=0:
                    raise MappingError(f'Porta {port}/{proto} tem uma concessão temporária de outro serviço. Aguarde expirar.')
                else:
                    self.borrowed.append((proto,port))
            for proto,port in missing:
                if self.stop.is_set():
                    raise MappingError('Partida encerrada.')
                if self.router.lookup(proto,port) is not None:
                    raise MappingError('Regra de porta mudou durante a configuração.')
                # Track the attempt before writing, to handle lost replies.
                self.owned.append((proto,port))
                self.router.add(proto,port,self.label)
                row=self.router.lookup(proto,port)
                if not self.owns(row,port) or not 0<row[4]<=LEASE:
                    raise MappingError('Roteador não confirmou concessão temporária.')
            self.thread=threading.Thread(target=self.renew,daemon=True)
            self.thread.start()
        except Exception:
            self.release()
            raise

    def renew(self):
        while not self.stop.wait(LEASE/3):
            try:
                for proto,port in self.borrowed:
                    row=self.router.lookup(proto,port)
                    if row is None or row[0]!=self.router.source or row[1]!=port or not row[3] or row[4]!=0:
                        raise MappingError('Regra preexistente deixou de estar disponível.')
                for proto,port in self.owned:
                    if self.stop.is_set():
                        return
                    row=self.router.lookup(proto,port)
                    if not self.owns(row,port):
                        raise MappingError('Regra de rede expirou ou mudou.')
                    self.router.add(proto,port,self.label)
                    renewed=self.router.lookup(proto,port)
                    if not self.owns(renewed,port) or not 0<renewed[4]<=LEASE:
                        raise MappingError('Renovação temporária não confirmada.')
            except Exception as exc:
                self.error=str(exc)
                return

    def release(self):
        self.stop.set()
        if self.thread and self.thread is not threading.current_thread():
            self.thread.join()
        for proto,port in reversed(self.owned):
            try:
                if self.owns(self.router.lookup(proto,port),port):
                    self.router.delete(proto,port)
            except Exception:
                # Finite leases expire even if the router is unavailable.
                pass
        self.owned.clear()

def prepare():
    data=nat.probe()
    if data['local'] == data['public']:
        # A public address assigned to the host needs no router lease.
        return hosting.public_ip(data['local']), None
    try:
        router=discover(data['local'])
    except (OSError,ValueError,MappingError,http.client.HTTPException) as exc:
        # Only fall back on discovery failure, never bypass a mapping conflict.
        from . import pcp
        try:
            return pcp.prepare(data)
        except (OSError,ValueError,MappingError) as pcp_error:
            raise MappingError(f'UPnP: {exc} | PCP: {pcp_error}') from pcp_error
    wan = router.external().strip()
    try:
        public=hosting.public_ip(wan)
    except ValueError as exc:
        try:
            reason = nat.classify(data['public'], wan)
        except ValueError:
            reason = 'O roteador informou um IPv4 WAN inválido.'
        raise MappingError(reason) from exc
    if public!=data['public']:
        raise MappingError('IPv4 do roteador difere do STUN: possível NAT adicional.')
    lease=Lease(router)
    lease.public=public
    lease.open()
    return public,lease
