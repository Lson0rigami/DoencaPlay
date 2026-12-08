"""Opt-in IPv4 STUN diagnostic (RFC 8489); not a NAT traversal implementation."""
import ipaddress
import secrets
import socket
import struct

COOKIE = 0x2112A442
SERVER = ('stun.l.google.com',19302)

def parse_response(data, transaction):
    if len(data)<20:
        raise ValueError('Resposta STUN curta.')
    kind,length,cookie,tx = struct.unpack('!HHI12s',data[:20])
    if kind!=0x0101 or cookie!=COOKIE or tx!=transaction or length%4 or length!=len(data)-20:
        raise ValueError('Resposta STUN incompatível.')
    offset=20
    while offset+4<=len(data):
        attr,size=struct.unpack('!HH',data[offset:offset+4])
        offset+=4
        padded=(size+3)&~3
        if offset+padded>len(data):
            raise ValueError('Atributo STUN truncado.')
        value=data[offset:offset+size]
        if attr==0x0020 and size==8 and value[:2]==b'\x00\x01':
            port,addr=struct.unpack('!HI',value[2:])
            return str(ipaddress.IPv4Address(addr^COOKIE)),port^(COOKIE>>16)
        offset+=padded
    raise ValueError('STUN não retornou mapeamento IPv4.')

def probe():
    transaction=secrets.token_bytes(12)
    packet=struct.pack('!HHI12s',1,0,COOKIE,transaction)
    with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
        sock.settimeout(4)
        sock.connect(SERVER)
        sock.send(packet)
        public,port=parse_response(sock.recv(4096),transaction)
        local=sock.getsockname()[0]
    if not ipaddress.IPv4Address(public).is_global:
        raise ValueError('STUN não retornou endereço global.')
    return {'local':local,'public':public,'port':port}

def classify(public, wan=''):
    observed=ipaddress.IPv4Address(public)
    if not wan.strip():
        return 'Sem IP WAN do roteador: não é possível distinguir NAT doméstico de CGNAT.'
    router=ipaddress.IPv4Address(wan.strip())
    if router.is_unspecified:
        return 'O roteador informou 0.0.0.0 como WAN. O IPv4 externo é desconhecido.'
    if router in ipaddress.IPv4Network('100.64.0.0/10'):
        return 'WAN na faixa compartilhada 100.64/10: forte indício de CGNAT.'
    if not router.is_global:
        return 'WAN não pública: possível NAT adicional (roteador ou operadora).'
    if router!=observed:
        return 'WAN diferente do endereço observado: possível NAT adicional, VPN ou outra rota.'
    return 'WAN coincide com STUN: IPv4 público provável. Portas de entrada ainda não verificadas.'
