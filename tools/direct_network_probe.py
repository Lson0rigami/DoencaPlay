"""Disposable namespace test of direct PCP mapping and IPv6 fallback.
Synthetic game endpoints, not a video/audio test. All addresses and rules
are isolated inside new namespaces; no host firewall changes.
"""
import ipaddress
import os
import secrets
import socket
import socketserver
import struct
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from doencaplay import pcp, routes, relay
from tools.private_relay_probe import TCP, UDP, retry, stop

PUBLIC='8.8.8.8'
HOST='192.168.55.2'
GATEWAY='192.168.55.1'
HOST6='2606:4700:100::2'
CLIENT6='2606:4700:200::2'

def ip(*args):
    return subprocess.run(['ip',*args],check=True)

def rule(action,proto,port):
    subprocess.run(['iptables','-t','nat',action,'PREROUTING','-d',PUBLIC,
        '-p',proto,'--dport',str(port),'-j','DNAT','--to-destination',f'{HOST}:{port}'],check=True)

def router():
    """Minimal test PCP responder. Real DNAT rules are applied in the edge namespace."""
    active={}
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.bind((GATEWAY,5351))
        while True:
            raw,peer=sock.recvfrom(1024)
            if len(raw) not in (60,64) or peer[0]!=HOST:
                continue
            v,op,res,lifetime=struct.unpack_from('!BBHI',raw)
            nonce,p,inside,outside,addr=struct.unpack_from('!12sB3xHH16s',raw,24)
            proto={6:'tcp',17:'udp'}.get(p)
            key=(proto,inside)
            if v!=2 or op!=1 or key not in relay.PORTS or inside!=outside or addr!=pcp.mapped(PUBLIC) or raw[8:24]!=pcp.mapped(HOST):
                continue
            code=0
            if lifetime:
                if key in active and active[key]!=nonce:
                    code=2
                elif key not in active:
                    rule('-A',proto,inside)
                    active[key]=nonce
            elif active.get(key)==nonce:
                rule('-D',proto,inside)
                del active[key]
            else:
                code=2
            head=struct.pack('!BBBBII12x',2,0x81,0,code,lifetime if not code else 0,100)
            sock.sendto(head+raw[24:60],peer)

class TCP6(socketserver.ThreadingTCPServer):
    address_family=socket.AF_INET6
class UDP6(socketserver.ThreadingUDPServer):
    address_family=socket.AF_INET6

def echo():
    servers=[socketserver.ThreadingTCPServer((HOST,p),TCP) for p in (47989,47984)]
    servers+=[socketserver.ThreadingUDPServer((HOST,47998),UDP)]
    servers+=[TCP6((HOST6,p),TCP) for p in (47989,47984)]
    servers+=[UDP6((HOST6,47998),UDP)]
    for server in servers:
        threading.Thread(target=server.serve_forever,daemon=True).start()
    threading.Event().wait()

def host(ready,finish):
    # Gateway is fixed only inside this controlled lab.
    lease=pcp.Lease(pcp.Router(HOST,PUBLIC,GATEWAY))
    lease.open()
    try:
        Path(ready).touch()
        end=time.monotonic()+40
        while not Path(finish).exists() and time.monotonic()<end:
            time.sleep(.1)
    finally:
        lease.release()

def check(target):
    result=routes.select([(target,True)],'Desktop',False)
    assert result[0]==target, result
    family=socket.AF_INET6 if ':' in target else socket.AF_INET
    with socket.socket(family,socket.SOCK_DGRAM) as sock:
        sock.settimeout(3)
        sock.sendto(b'dp-direct-udp',(target,47998))
        assert sock.recv(1024)==b'dp-direct-udp'
    print('PASS: TCP route and UDP echo',target,flush=True)

def main():
    assert os.geteuid()==0
    base='dx'+secrets.token_hex(3)
    edge,hostns,client=[base+c for c in 'ehc']
    created=[]
    children=[]
    def cmd(ns,*args):
        return ['ip','netns','exec',ns,*map(str,args)]
    def run(ns,*args):
        subprocess.run(cmd(ns,*args),check=True,timeout=55)
    def launch(ns,*args):
        p=subprocess.Popen(cmd(ns,*args))
        children.append(p)
        return p
    with tempfile.TemporaryDirectory() as tmp:
        ready,finish=Path(tmp)/'ready',Path(tmp)/'finish'
        try:
            for ns in (edge,hostns,client):
                ip('netns','add',ns)
                created.append(ns)
                ip('-n',ns,'link','set','lo','up')
                run(ns,'sysctl','-w','net.ipv6.conf.all.disable_ipv6=0')
            for idx,peer,left,right,left6,right6 in (
                (1,hostns,GATEWAY+'/24',HOST+'/24','2606:4700:100::1/64',HOST6+'/64'),
                (2,client,PUBLIC+'/24','8.8.8.9/24','2606:4700:200::1/64',CLIENT6+'/64')):
                a,b=f'{base}a{idx}',f'{base}b{idx}'
                ip('link','add',a,'type','veth','peer','name',b)
                ip('link','set',a,'netns',edge)
                ip('link','set',b,'netns',peer)
                for ns,dev,v4,v6 in ((edge,a,left,left6),(peer,b,right,right6)):
                    ip('-n',ns,'addr','add',v4,'dev',dev)
                    ip('-n',ns,'-6','addr','add',v6,'dev',dev,'nodad')
                    ip('-n',ns,'link','set',dev,'up')
            ip('-n',hostns,'route','add','default','via',GATEWAY)
            # No IPv4 default route on guest. It can only reach edge's public address.
            ip('-n',hostns,'-6','route','add','default','via','2606:4700:100::1')
            ip('-n',client,'-6','route','add','default','via','2606:4700:200::1')
            run(edge,'sysctl','-w','net.ipv4.ip_forward=1')
            run(edge,'sysctl','-w','net.ipv6.conf.all.forwarding=1')
            run(edge,'iptables','-P','FORWARD','ACCEPT')
            run(edge,'ip6tables','-P','FORWARD','ACCEPT')
            assert subprocess.run(cmd(client,'ip','route','get',HOST),capture_output=True).returncode!=0
            launch(edge,sys.executable,'-m','tools.direct_network_probe','router')
            launch(hostns,sys.executable,'-m','tools.direct_network_probe','echo')
            time.sleep(1)
            proc=launch(hostns,sys.executable,'-m','tools.direct_network_probe','host',ready,finish)
            deadline=time.monotonic()+20
            while not ready.exists() and time.monotonic()<deadline and proc.poll() is None:
                time.sleep(.2)
            assert ready.exists(),'PCP mapping failed'
            run(client,sys.executable,'-m','tools.direct_network_probe','check',PUBLIC)
            run(client,sys.executable,'-m','tools.direct_network_probe','check',HOST6)
            finish.touch()
            assert proc.wait(timeout=20)==0
            result=subprocess.run(cmd(edge,'iptables','-t','nat','-S','PREROUTING'),capture_output=True,check=True)
            assert b'DNAT' not in result.stdout,'PCP rules not cleaned'
            run(client,sys.executable,'-c',"from doencaplay.routes import select; assert select([('8.8.8.8',True)],'Desktop',False)[0] is None")
            print('PASS: isolated IPv4 PCP DNAT, IPv6, UDP, TCP, cleanup.',flush=True)
        finally:
            finish.touch()
            for p in reversed(children):
                stop(p)
            for ns in reversed(created):
                subprocess.run(['ip','netns','del',ns],check=False)

if __name__=='__main__':
    modes={'router':router,'echo':echo,'host':host,'check':check}
    if len(sys.argv)>1:
        modes[sys.argv[1]](*sys.argv[2:])
    else:
        main()
