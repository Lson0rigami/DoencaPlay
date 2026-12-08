"""Doencaplay v1: bounded newline-delimited JSON over a private TCP connection."""
import json
import socket
import time

VERSION = 1
MAX_FRAME = 1024
BUTTONS = ('a', 'b', 'x', 'y', 'lb', 'rb', 'back', 'start', 'guide', 'ls', 'rs')
AXES = ('lx', 'ly', 'rx', 'ry', 'lt', 'rt', 'dx', 'dy')
LIMITS = [(-32768, 32767)] * 4 + [(0, 32767)] * 2 + [(-1, 1)] * 2
NEUTRAL = {'type': 'state', 'buttons': 0, 'axes': [0] * 8}


def send(sock, message):
    data = json.dumps(message, separators=(',', ':'), ensure_ascii=True).encode() + b'\n'
    if len(data) > MAX_FRAME:
        raise ValueError('Frame muito grande')
    sock.sendall(data)


class Reader:
    def __init__(self, sock):
        self.sock = sock
        self.buffer = bytearray()

    def receive(self, timeout=2):
        deadline = time.monotonic() + timeout
        while True:
            end = self.buffer.find(b'\n')
            if end >= 0:
                if end + 1 > MAX_FRAME:
                    raise ValueError('Frame muito grande')
                data = bytes(self.buffer[:end])
                del self.buffer[:end+1]
                message = json.loads(data)
                if not isinstance(message, dict):
                    raise ValueError('Mensagem inválida')
                return message
            if len(self.buffer) >= MAX_FRAME:
                raise ValueError('Frame muito grande')
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError('Sem dados do cliente')
            self.sock.settimeout(remaining)
            data = self.sock.recv(MAX_FRAME - len(self.buffer))
            if not data:
                raise EOFError('Conexão encerrada')
            self.buffer.extend(data)


def validate_state(message):
    if set(message) != {'type', 'buttons', 'axes'} or message['type'] != 'state':
        raise ValueError('Estado inválido')
    buttons, axes = message['buttons'], message['axes']
    if type(buttons) is not int or not 0 <= buttons < 1 << len(BUTTONS):
        raise ValueError('Botões inválidos')
    if not isinstance(axes, list) or len(axes) != len(AXES):
        raise ValueError('Eixos inválidos')
    if any(type(v) is not int or not lo <= v <= hi for v, (lo, hi) in zip(axes, LIMITS)):
        raise ValueError('Valor de eixo inválido')
    return buttons, tuple(axes)
