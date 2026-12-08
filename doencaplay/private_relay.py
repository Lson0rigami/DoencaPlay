"""Private room transport: experimental STCP/SUDP through an operator relay.
No GUI activation or public service provisioned. Configurations contain secrets.
"""
import ipaddress
import re
import secrets
from . import relay

def new_room():
    return 'dp-'+secrets.token_hex(12),secrets.token_urlsafe(32)

def room_name(value):
    if not isinstance(value,str) or not re.fullmatch(r'dp-[a-f0-9]{24}',value):
        raise ValueError('Identificador de sala inválido.')
    return value

def loopback(value):
    ip=ipaddress.IPv4Address(value)
    if not ip.is_loopback:
        raise ValueError('O túnel do visitante só pode escutar em loopback.')
    return str(ip)

def server_config(token,certificate,key,*,bind='0.0.0.0',port=relay.BIND_PORT):
    cfg=relay.server_config(token,certificate,key,bind=bind,port=port)
    # Even a registered public TCP/UDP proxy cannot open a public interface.
    cfg['proxyBindAddr']='127.0.0.1'
    cfg['allowPorts']=[{'single':1}]
    return cfg

def common(server,token,ca,room,port):
    cfg=relay.client_config(server,token,ca,port=port)
    cfg.pop('proxies')
    cfg['user']=room_name(room)
    cfg['loginFailExit']=False
    return cfg

def host_config(server,token,ca,room,key,*,port=relay.BIND_PORT):
    cfg=common(server,token,ca,room,port)
    key=relay.validate_token(key)
    cfg['proxies']=[{'name':f'game-{proto}-{number}','type':'stcp' if proto=='tcp' else 'sudp',
                     'localIP':'127.0.0.1','localPort':number,'secretKey':key}
                    for proto,number in relay.PORTS]
    return cfg

def guest_config(server,token,ca,room,key,*,bind='127.0.0.1',port=relay.BIND_PORT):
    cfg=common(server,token,ca,room,port)
    key=relay.validate_token(key)
    bind=loopback(bind)
    cfg['visitors']=[{'name':f'visit-{proto}-{number}','type':'stcp' if proto=='tcp' else 'sudp',
                      'serverName':f'game-{proto}-{number}','bindAddr':bind,
                      'bindPort':number,'secretKey':key}
                     for proto,number in relay.PORTS]
    return cfg
