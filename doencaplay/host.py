"""Run on the Linux computer hosting the game."""
import argparse
import hmac
import ipaddress
import secrets
import socket
import socketserver
import threading
import time
from . import protocol as p
from .gamepad import VirtualGamepad


class Host(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
    def __init__(self, address, token, players=3, factory=VirtualGamepad):
        self.token = token
        self.factory = factory
        self.free = set(range(1, players + 1))
        self.lock = threading.Lock()
        self.connections = threading.BoundedSemaphore(players + 4)
        self.active = set()
        super().__init__(address, Handler)

    def process_request(self, request, address):
        if not self.connections.acquire(blocking=False):
            self.shutdown_request(request)
            return
        with self.lock:
            self.active.add(request)
        try:
            super().process_request(request, address)
        except BaseException:
            with self.lock:
                self.active.discard(request)
            self.connections.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            with self.lock:
                self.active.discard(request)
            self.connections.release()

    def disconnect_all(self):
        with self.lock:
            for sock in self.active:
                try:
                    sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

    def reserve(self):
        with self.lock:
            if not self.free:
                return None
            slot = min(self.free)
            self.free.remove(slot)
            return slot

    def release(self, slot):
        with self.lock:
            self.free.add(slot)


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        slot = pad = None
        sock = self.request
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        reader = p.Reader(sock)
        try:
            hello = reader.receive(5)
            token = hello.get('token')
            if (hello.get('type') != 'hello' or hello.get('version') != p.VERSION
                    or not isinstance(token, str)
                    or not hmac.compare_digest(token.encode(), self.server.token.encode())):
                p.send(sock, {'type': 'error', 'message': 'Acesso negado'})
                return
            slot = self.server.reserve()
            if slot is None:
                p.send(sock, {'type': 'error', 'message': 'Sala cheia'})
                return
            try:
                pad = self.server.factory(slot)
            except OSError as exc:
                print(f'Falha uinput: {exc}', flush=True)
                p.send(sock, {'type': 'error', 'message': 'Host não conseguiu criar o controle virtual'})
                return
            p.send(sock, {'type': 'welcome', 'slot': slot})
            print(f'Controle remoto {slot} conectado', flush=True)
            window, count = time.monotonic(), 0
            while True:
                state = p.validate_state(reader.receive(2))
                now = time.monotonic()
                if now - window >= 1:
                    window, count = now, 0
                count += 1
                if count > 180:
                    raise ValueError('Taxa de mensagens excessiva')
                pad.apply(*state)
        except (OSError, EOFError, ValueError) as exc:
            print(f'Conexão encerrada: {exc}', flush=True)
        finally:
            try:
                if pad is not None:
                    pad.close()
            finally:
                if slot is not None:
                    self.server.release(slot)
                    print(f'Controle remoto {slot} liberado', flush=True)


def main():
    parser = argparse.ArgumentParser(description='Doencaplay host Linux')
    parser.add_argument('--bind', default='127.0.0.1', help='IPv4 local ou do Tailscale')
    parser.add_argument('--port', type=int, default=48123)
    parser.add_argument('--players', type=int, choices=range(1, 5), default=3)
    args = parser.parse_args()
    try:
        ip = ipaddress.IPv4Address(args.bind)
    except ValueError:
        parser.error('Informe um endereço IPv4 válido')
    if not (ip.is_loopback or ip in ipaddress.ip_network('100.64.0.0/10')):
        parser.error('Por segurança, use localhost ou o IP privado do Tailscale; não exponha na internet.')
    token = secrets.token_urlsafe(24)
    with Host((args.bind, args.port), token, args.players) as server:
        print(f'Doencaplay | {args.bind}:{args.port} | {args.players} controles remotos')
        print(f'Código privado: {token}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('\nEncerrando sala...')
        finally:
            server.disconnect_all()
            # Give handlers a short bounded opportunity to close virtual devices.
            deadline = time.monotonic() + 2
            while time.monotonic() < deadline:
                with server.lock:
                    if not server.active:
                        break
                time.sleep(.02)

if __name__ == '__main__':
    main()
