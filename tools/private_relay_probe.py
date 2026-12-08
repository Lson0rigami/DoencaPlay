"""Three visitor processes; authenticated TCP/UDP, rejection and recovery.
Loopback lab, not physical streaming or an internet deployment.
"""
import concurrent.futures
import secrets
import socket
import socketserver
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from doencaplay import private_relay as pr, relay

class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        data=self.request.recv(1024)
        self.request.sendall(data)

class UDP(socketserver.BaseRequestHandler):
    def handle(self):
        data,sock=self.request
        sock.sendto(data,self.client_address)

def exchange(address,proto,payload):
    if proto=='tcp':
        with socket.create_connection((address,47989),timeout=2) as sock:
            sock.settimeout(2)
            sock.sendall(payload)
            if sock.recv(1024)!=payload:
                raise OSError('Invalid TCP echo')
    else:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
            sock.settimeout(2)
            sock.sendto(payload,(address,47998))
            if sock.recv(1024)!=payload:
                raise OSError('Invalid UDP echo')

def retry(address,proto,payload,seconds=40):
    deadline=time.monotonic()+seconds
    while time.monotonic()<deadline:
        try:
            exchange(address,proto,payload)
            return
        except OSError:
            time.sleep(.4)
    raise RuntimeError(f'{proto} unavailable at {address}')

def stop(process):
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=6)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=6)

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        binary=relay.install(root/'bin')
        cert,key=root/'cert.pem',root/'key.pem'
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                        '-subj','/CN=127.0.0.2','-addext','subjectAltName=IP:127.0.0.2',
                        '-keyout',str(key),'-out',str(cert)],check=True,capture_output=True)
        token=secrets.token_urlsafe(32)
        room,secret=pr.new_room()
        server=relay.write_config(root/'server.json',pr.server_config(token,cert,key,bind='127.0.0.2'))
        host=relay.write_config(root/'host.json',pr.host_config('127.0.0.2',token,cert,room,secret))
        addresses=['127.0.0.3','127.0.0.4','127.0.0.5']
        guests=[relay.write_config(root/f'guest{i}.json',pr.guest_config('127.0.0.2',token,cert,room,secret,bind=address)) for i,address in enumerate(addresses)]
        bad=relay.write_config(root/'bad.json',pr.guest_config('127.0.0.2',token,cert,room,secrets.token_urlsafe(32),bind='127.0.0.6'))
        listeners=[socketserver.ThreadingTCPServer(('127.0.0.1',47989),TCP),
                   socketserver.ThreadingUDPServer(('127.0.0.1',47998),UDP)]
        processes=[]
        def launch(exe,conf):
            subprocess.run([str(binary/exe),'verify','-c',str(conf)],check=True)
            p=subprocess.Popen([str(binary/exe),'-c',str(conf)])
            processes.append(p)
            return p
        def roundtrip():
            with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
                futures=[pool.submit(retry,address,proto,f'{i}:{proto}'.encode()) for i,address in enumerate(addresses) for proto in ('tcp','udp')]
                for future in futures:
                    future.result()
        try:
            for listener in listeners:
                threading.Thread(target=listener.serve_forever,daemon=True).start()
            launch('frps',server)
            time.sleep(1)
            host_process=launch('frpc',host)
            for conf in guests:
                launch('frpc',conf)
            roundtrip()
            print('PASS: three visitors, concurrent TCP and UDP.',flush=True)
            bad_process=launch('frpc',bad)
            time.sleep(2)
            for proto in ('tcp','udp'):
                try:
                    exchange('127.0.0.6',proto,b'not-authorized')
                except OSError:
                    pass
                else:
                    raise AssertionError('Wrong room secret reached host')
            assert bad_process.poll() is None,'Negative test visitor did not start'
            stop(bad_process)
            for port in (47984,47989,47990,48010):
                try:
                    with socket.create_connection(('127.0.0.2',port),timeout=.5):
                        raise AssertionError('Public listener found')
                except OSError:
                    pass
            print('PASS: invalid room secret denied; no public TCP streaming/admin listeners.',flush=True)
            stop(host_process)
            time.sleep(1)
            launch('frpc',host)
            roundtrip()
            print('PASS: three visitors recover after host transport restart.',flush=True)
        finally:
            for process in reversed(processes):
                stop(process)
            for listener in listeners:
                listener.shutdown()
                listener.server_close()

if __name__=='__main__':
    main()
