"""Linux namespaces: host and three visitors cannot route directly to each other.
The relay is the only shared endpoint, reachable through four distinct veth links.
Run only on a disposable CI runner with root network namespace permissions.
"""
import concurrent.futures
import os
import secrets
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path
from doencaplay import private_relay as pr, relay
from tools.private_relay_probe import TCP, UDP, retry, stop

def ip(*args,**kwargs):
    return subprocess.run(['ip',*args],check=True,**kwargs)

def echo():
    listeners=[socketserver.ThreadingTCPServer(('127.0.0.1',47989),TCP),
               socketserver.ThreadingUDPServer(('127.0.0.1',47998),UDP)]
    for listener in listeners:
        threading.Thread(target=listener.serve_forever,daemon=True).start()
    threading.Event().wait()

def main():
    if os.geteuid()!=0:
        raise SystemExit('Network namespace test requires root on disposable runner')
    prefix='dp'+secrets.token_hex(3)
    names=[prefix+x for x in ('r','h','a','b','c')]
    central,host,*guests=names
    created=[]
    processes=[]
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        binaries=relay.install(root/'bin')
        cert,key=root/'cert.pem',root/'key.pem'
        san=','.join(f'IP:10.201.{i}.1' for i in range(1,5))
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                        '-subj','/CN=Doencaplay CI','-addext','subjectAltName='+san,
                        '-keyout',str(key),'-out',str(cert)],check=True,capture_output=True)
        token=secrets.token_urlsafe(32)
        room,secret=pr.new_room()
        def command(ns,*args):
            return ['ip','netns','exec',ns,*map(str,args)]
        def launch(ns,*args):
            p=subprocess.Popen(command(ns,*args))
            processes.append(p)
            return p
        def roundtrip(ns,index):
            subprocess.run(command(ns,sys.executable,'-m','tools.isolated_relay_probe','visit',index),check=True,timeout=60)
        try:
            for name in names:
                ip('netns','add',name)
                created.append(name)
                ip('-n',name,'link','set','lo','up')
            for i,peer in enumerate((host,*guests),1):
                a,b=f'{prefix}a{i}',f'{prefix}b{i}'
                ip('link','add',a,'type','veth','peer','name',b)
                try:
                    ip('link','set',a,'netns',central)
                    ip('link','set',b,'netns',peer)
                except Exception:
                    subprocess.run(['ip','link','del',a],capture_output=True)
                    subprocess.run(['ip','link','del',b],capture_output=True)
                    raise
                ip('-n',central,'addr','add',f'10.201.{i}.1/24','dev',a)
                ip('-n',peer,'addr','add',f'10.201.{i}.2/24','dev',b)
                ip('-n',central,'link','set',a,'up')
                ip('-n',peer,'link','set',b,'up')
            subprocess.run(command(central,'sysctl','-w','net.ipv4.ip_forward=0'),check=True)
            for guest in guests:
                result=subprocess.run(command(guest,'ip','route','get','10.201.1.2'),capture_output=True)
                assert result.returncode!=0,'Guest has unintended direct route to host'
            server=relay.write_config(root/'server.json',pr.server_config(token,cert,key))
            hostconf=relay.write_config(root/'host.json',pr.host_config('10.201.1.1',token,cert,room,secret))
            launch(host,sys.executable,'-m','tools.isolated_relay_probe','echo')
            launch(central,binaries/'frps','-c',server)
            time.sleep(1)
            launch(host,binaries/'frpc','-c',hostconf)
            for i,guest in enumerate(guests,2):
                conf=relay.write_config(root/f'guest{i}.json',pr.guest_config(f'10.201.{i}.1',token,cert,room,secret))
                launch(guest,binaries/'frpc','-c',conf)
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(lambda pair:roundtrip(*pair),enumerate_guests(guests)))
            assert all(p.poll() is None for p in processes),'Unexpected process exit'
            print('PASS: three isolated guest networks, no direct route, TCP/UDP through private relay.',flush=True)
        finally:
            for process in reversed(processes):
                stop(process)
            for name in reversed(created):
                subprocess.run(['ip','netns','del',name],check=False)

def enumerate_guests(guests):
    return [(ns,str(i)) for i,ns in enumerate(guests)]

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='echo':
        echo()
    elif len(sys.argv)>2 and sys.argv[1]=='visit':
        for protocol in ('tcp','udp'):
            retry('127.0.0.1',protocol,(sys.argv[2]+':'+protocol).encode(),seconds=25)
    else:
        main()
