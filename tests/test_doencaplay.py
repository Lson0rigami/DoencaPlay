import socket
import threading
import time
import unittest
from doencaplay import protocol as p
from doencaplay.host import Host


class FakePad:
    instances = []
    def __init__(self, slot):
        self.slot, self.states, self.closed = slot, [], False
        self.instances.append(self)
    def apply(self, buttons, axes):
        self.states.append((buttons, axes))
    def close(self):
        self.apply(0, (0,) * 8)
        self.closed = True


class Tests(unittest.TestCase):
    def setUp(self):
        FakePad.instances.clear()
        self.server = Host(('127.0.0.1', 0), 'test-secret', 2, FakePad)
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': .02})
        self.thread.start()
    def tearDown(self):
        self.server.shutdown()
        self.server.disconnect_all()
        self.server.server_close()
        self.thread.join()
    def connect(self, token='test-secret'):
        sock = socket.create_connection(self.server.server_address, timeout=2)
        self.addCleanup(sock.close)
        p.send(sock, {'type':'hello','version':1,'token':token})
        return sock, p.Reader(sock).receive()
    def wait_for(self, predicate):
        for _ in range(100):
            if predicate(): return
            time.sleep(.01)
        self.fail('Evento esperado não recebido')
    def test_independent_players_and_release(self):
        a, ar = self.connect()
        b, br = self.connect()
        self.assertEqual((ar['slot'], br['slot']), (1,2))
        p.send(a, {**p.NEUTRAL,'buttons':1})
        p.send(b, {**p.NEUTRAL,'buttons':2})
        self.wait_for(lambda: all(x.states for x in FakePad.instances))
        self.assertEqual([x.states[0][0] for x in FakePad.instances], [1,2])
        c, cr = self.connect()
        self.assertEqual(cr['type'], 'error')
        a.close()
        self.wait_for(lambda: FakePad.instances[0].closed and 1 in self.server.free)
        self.assertEqual(FakePad.instances[0].states[-1], (0,(0,)*8))
        d, dr = self.connect()
        self.assertEqual(dr['slot'], 1)
        b.close(); c.close(); d.close()
        self.wait_for(lambda: all(x.closed for x in FakePad.instances))
    def test_authentication(self):
        sock, response = self.connect('wrong')
        self.assertEqual(response['type'], 'error')
        self.assertEqual(FakePad.instances, [])
    def test_bad_state_releases_pad(self):
        sock, _ = self.connect()
        p.send(sock, {**p.NEUTRAL, 'axes':[999999]*8})
        self.wait_for(lambda: FakePad.instances[0].closed)
    def test_oversized_frame(self):
        with socket.create_connection(self.server.server_address, timeout=2) as sock:
            sock.sendall(b'x'*p.MAX_FRAME)
            self.assertEqual(sock.recv(1), b'')
        self.assertEqual(FakePad.instances, [])
    def test_idle_timeout_releases_pad(self):
        sock, _ = self.connect()
        deadline = time.monotonic()+3
        while time.monotonic()<deadline and not FakePad.instances[0].closed:
            time.sleep(.02)
        self.assertTrue(FakePad.instances[0].closed)

if __name__ == '__main__': unittest.main()
