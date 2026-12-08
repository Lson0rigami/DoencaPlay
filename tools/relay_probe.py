"""Run official frpc/frps and verify TCP + UDP through TLS in a local lab.
Uses separate loopback addresses: relay 127.0.0.2, host 127.0.0.1.
No public listener; this is not a Sunshine/Moonlight stream test.
"""
import secrets
import socket
import socketserver
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from doencaplay import relay

class TCP(socketserver.BaseRequestHandler):
    def handle(self):
        self.request.sendall(self.request.recv(1024))

class UDP(socketserver.BaseRequestHandler):
    def handle(self):
        data,sock=self.request
        sock.sendto(data,self.client_address)

def main():
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        binary=relay.install(root/'bin')
        cert,key=root/'cert.pem',root/'key.pem'
        subprocess.run(['openssl','req','-x509','-newkey','rsa:2048','-nodes','-days','1',
                        '-subj','/CN=127.0.0.2','-addext','subjectAltName=IP:127.0.0.2',
                        '-keyout',str(key),'-out',str(cert)],check=True,capture_output=True)
        token=secrets.token_urlsafe(32)
        server=relay.write_config(root/'server.json',relay.server_config(token,cert,key,bind='127.0.0.2'))
        client=relay.write_config(root/'client.json',relay.client_config('127.0.0.2',token,cert))
        for exe,conf in [('frps',server),('frpc',client)]:
            subprocess.run([str(binary/exe),'verify','-c',str(conf)],check=True)
        listeners=[socketserver.TCPServer(('127.0.0.1',47989),TCP),
                   socketserver.UDPServer(('127.0.0.1',47998),UDP)]
        processes=[]
        try:
            for listener in listeners:
                threading.Thread(target=listener.serve_forever,daemon=True).start()
            processes.append(subprocess.Popen([str(binary/'frps'),'-c',str(server)]))
            time.sleep(1)
            processes.append(subprocess.Popen([str(binary/'frpc'),'-c',str(client)]))
            for _ in range(30):
                try:
                    with socket.create_connection(('127.0.0.2',47989),timeout=1) as sock:
                        sock.settimeout(2)
                        sock.sendall(b'doencaplay-tcp')
                        assert sock.recv(1024)==b'doencaplay-tcp'
                    break
                except OSError:
                    time.sleep(.5)
            else:
                raise RuntimeError('TCP relay unavailable')
            with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
                sock.settimeout(3)
                sock.sendto(b'doencaplay-udp',('127.0.0.2',47998))
                assert sock.recv(1024)==b'doencaplay-udp'
            try:
                with socket.create_connection(('127.0.0.2',47990),timeout=.5):
                    raise AssertionError('Admin port must not be exposed')
            except OSError:
                pass
            print('PASS: official TLS relay, TCP and UDP echo, admin port not exposed.',flush=True)
        finally:
            for process in reversed(processes):
                process.terminate()
                try: process.wait(timeout=5)
                except subprocess.TimeoutExpired: process.kill(); process.wait()
            for listener in listeners:
                listener.shutdown()
                listener.server_close()

if __name__=='__main__':
    main()
