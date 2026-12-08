"""PCP MAP (RFC 6887) fallback, restricted to the local gateway and game ports."""
import ipaddress
import json
import secrets
import shutil
import socket
import struct
import sys
import threading
from . import external, hosting, portmap, relay

VERSION=2
MAP=1
LIFETIME=600
PREFER_FAILURE=b'\x02\x00\x00\x00'

def mapped(ip):
    return ipaddress.IPv6Address('::ffff:'+str(ipaddress.IPv4Address(ip))).packed

def gateway(source):
    source=portmap.local_router(source)
    if sys.platform.startswith('linux') and shutil.which('ip'):
        result=external.run(['ip','-j','-4','route','get','1.1.1.1','from',source],timeout=4)
        if result.returncode==0:
            rows=json.loads(result.stdout)
            if len(rows)==1 and rows[0].get('gateway'):
                return portmap.local_router(rows[0]['gateway'])
    if sys.platform=='win32':
        ps=shutil.which('powershell.exe')
        if ps:
            result=external.run([ps,'-NoProfile','-NonInteractive','-Command',
                'Get-NetIPConfiguration | ForEach-Object { [pscustomobject]@{ IP=@($_.IPv4Address.IPAddress); Gateway=@($_.IPv4DefaultGateway.NextHop) } } | ConvertTo-Json -Compress'],timeout=6)
            if result.returncode==0:
                rows=json.loads(result.stdout.decode('utf-8-sig'))
                rows=[rows] if isinstance(rows,dict) else rows
                choices={g for row in rows or [] if source in (row.get('IP') or []) for g in (row.get('Gateway') or []) if g}
                if len(choices)==1:
                    return portmap.local_router(choices.pop())
    raise portmap.MappingError('Gateway IPv4 único não identificado para PCP.')

def packet(source,public,proto,port,nonce,lifetime):
    if (proto,port) not in relay.PORTS or len(nonce)!=12 or not 0<=lifetime<=LIFETIME:
        raise ValueError('Solicitação PCP fora das portas de jogo.')
    return (struct.pack('!BBHI',VERSION,MAP,0,lifetime)+mapped(source)+
            struct.pack('!12sB3xHH16s',nonce,6 if proto=='tcp' else 17,port,port,mapped(public))+
            (PREFER_FAILURE if lifetime else b''))

def response(data,public,proto,port,nonce,lifetime):
    if len(data)<24 or data[0]!=VERSION or data[1]!=0x81:
        raise portmap.MappingError('Resposta PCP inválida.')
    if data[3]:
        raise portmap.MappingError(f'Gateway recusou PCP (código {data[3]}).')
    if len(data)<60 or len(data)%4:
        raise portmap.MappingError('Resposta MAP incompleta.')
    granted,epoch=struct.unpack_from('!II',data,4)
    n,p,inside,outside,addr=struct.unpack_from('!12sB3xHH16s',data,24)
    if (n,p,inside,outside,addr)!=(nonce,6 if proto=='tcp' else 17,port,port,mapped(public)):
        raise portmap.MappingError('Gateway retornou mapeamento diferente do solicitado.')
    if (lifetime and not 0<granted<=LIFETIME) or (not lifetime and granted!=0):
        raise portmap.MappingError('Gateway não confirmou concessão PCP temporária.')
    return granted,epoch

class Router:
    def __init__(self,source,public,peer):
        self.source=portmap.local_router(source)
        self.public=hosting.public_ip(public)
        self.peer=portmap.local_router(peer)

    def map(self,proto,port,nonce,lifetime):
        req=packet(self.source,self.public,proto,port,nonce,lifetime)
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
            sock.bind((self.source,0))
            sock.connect((self.peer,5351))
            for timeout in (.8,1.6):
                sock.settimeout(timeout)
                sock.send(req)
                try:
                    data=sock.recv(1024)
                except socket.timeout:
                    continue
                return response(data,self.public,proto,port,nonce,lifetime)
        raise portmap.MappingError('Gateway não respondeu ao PCP.')

class Lease:
    method='PCP'
    def __init__(self,router):
        self.router=router
        self.public=router.public
        self.owned=[]
        self.error=None
        self.stop=threading.Event()
        self.thread=None
        self.interval=LIFETIME/3

    def open(self):
        try:
            for proto,port in relay.PORTS:
                nonce=secrets.token_bytes(12)
                # Only delete confirmed grants. Unknown outcomes expire on gateway.
                duration,_=self.router.map(proto,port,nonce,LIFETIME)
                self.owned.append((proto,port,nonce))
                self.interval=min(self.interval,max(.1,duration/3))
            self.thread=threading.Thread(target=self.renew,daemon=True)
            self.thread.start()
        except Exception:
            self.release()
            raise

    def renew(self):
        while not self.stop.wait(self.interval):
            try:
                for proto,port,nonce in self.owned:
                    if self.stop.is_set():
                        return
                    duration,_=self.router.map(proto,port,nonce,LIFETIME)
                    self.interval=min(self.interval,max(.1,duration/3))
            except Exception as exc:
                self.error=str(exc)
                return

    def release(self):
        self.stop.set()
        if self.thread and self.thread is not threading.current_thread():
            self.thread.join()
        for proto,port,nonce in reversed(self.owned):
            try:
                self.router.map(proto,port,nonce,0)
            except Exception:
                pass
        self.owned.clear()

def prepare(data):
    router=Router(data['local'],data['public'],gateway(data['local']))
    lease=Lease(router)
    lease.open()
    return lease.public,lease
