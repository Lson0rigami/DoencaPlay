"""Synthetic gamepad end-to-end probe, used in separate Linux network namespaces."""
import argparse
import json
import socket
import time
from pathlib import Path
from doencaplay.host import Host
from doencaplay import protocol as p

TOKEN = 'ci-test-only-not-a-real-room-secret'

def host(address, output):
    path = Path(output)
    class RecordingPad:
        def __init__(self, slot):
            self.slot = slot
        def record(self, buttons, axes, closed=False):
            # Each line is small, and opening in append mode serializes writes.
            with path.open('a', encoding='utf-8') as f:
                f.write(json.dumps({'slot': self.slot, 'buttons': buttons,
                                    'axes': list(axes), 'closed': closed}) + '\n')
        def apply(self, buttons, axes):
            self.record(buttons, axes)
        def close(self):
            self.record(0, (0,)*8, True)
    with Host((address, 48123), TOKEN, 2, RecordingPad) as server:
        server.serve_forever()

def connect(address):
    sock = socket.create_connection((address, 48123), timeout=3)
    p.send(sock, {'type':'hello', 'version':p.VERSION, 'token':TOKEN})
    msg = p.Reader(sock).receive(3)
    assert msg['type'] == 'welcome', msg
    return sock, msg['slot']

def client(address):
    a, first = connect(address)
    b, second = connect(address)
    with a, b:
        assert first != second
        for _ in range(60):
            p.send(a, {'type':'state','buttons':1,'axes':[1200,0,0,0,0,0,0,0]})
            p.send(b, {'type':'state','buttons':2,'axes':[-1200,0,0,0,0,0,0,0]})
            time.sleep(1/60)
    time.sleep(.2)

def verify(output):
    records = [json.loads(line) for line in Path(output).read_text().splitlines()]
    for slot, buttons, axis in [(1,1,1200),(2,2,-1200)]:
        received = [r for r in records if r['slot']==slot and not r['closed']]
        assert len(received) == 60, (slot,len(received))
        assert all(r['buttons']==buttons and r['axes'][0]==axis for r in received)
        assert any(r['slot']==slot and r['closed'] and r['buttons']==0 and r['axes']==[0]*8 for r in records)
    print('PASS: 120 states, two independent players, neutral release on disconnect.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['host','client','verify'])
    parser.add_argument('--address', default='100.64.42.1')
    parser.add_argument('--output', default='/tmp/doencaplay-probe.jsonl')
    args = parser.parse_args()
    if args.mode == 'host': host(args.address,args.output)
    elif args.mode == 'client': client(args.address)
    else: verify(args.output)
