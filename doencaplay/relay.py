"""Experimental reverse relay foundation. Never activated implicitly by the GUI."""
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tarfile
import zipfile
import tempfile
from urllib.request import Request, urlopen
from . import components, external, streaming

TAG = 'v0.72.0'
ASSET = 'frp_0.72.0_linux_amd64.tar.gz'
URL = 'https://github.com/fatedier/frp/releases/download/'+TAG+'/'+ASSET
SHA256 = 'daf719b32ca2778770bb92955e231a07414d754378b9af328aa2642862479804'
SIZE = 14564595
# Only game traffic. The Sunshine admin port 47990 must never be relayed.
PORTS = (('tcp',47984),('tcp',47989),('tcp',48010),
         ('udp',47998),('udp',47999),('udp',48000))
BIND_PORT = 7000
WINDOWS_ASSET = 'frp_0.72.0_windows_amd64.zip'
WINDOWS_SHA256 = '5197c1b69564089cdc229fc1260a0e25db1e722b1b7db45fe1542c3c43edf9ae'
WINDOWS_SIZE = 14472216

def install(directory=None):
    windows=sys.platform=='win32'
    if not (windows or sys.platform.startswith('linux')) or components.platform.machine().lower() not in ('x86_64','amd64'):
        raise ValueError('Relay experimental disponível somente em Linux/Windows x86_64.')
    asset,expected,size=(WINDOWS_ASSET,WINDOWS_SHA256,WINDOWS_SIZE) if windows else (ASSET,SHA256,SIZE)
    names=('frpc.exe',) if windows else ('frpc','frps')
    directory=Path(directory) if directory else components.root()/'relay'/TAG
    if all((directory/n).is_file() for n in names):
        return directory
    directory.parent.mkdir(parents=True,exist_ok=True)
    if directory.exists():
        raise ValueError('Diretório de relay incompleto; não será sobrescrito.')
    with tempfile.TemporaryDirectory(dir=directory.parent) as tmp:
        tmp=Path(tmp)
        archive=tmp/asset
        digest=hashlib.sha256()
        total=0
        with urlopen(Request('https://github.com/fatedier/frp/releases/download/'+TAG+'/'+asset,headers={'User-Agent':'Doencaplay'}),timeout=30,context=components.download_context()) as src, archive.open('wb') as out:
            while True:
                chunk=src.read(1024*1024)
                if not chunk:
                    break
                total+=len(chunk)
                if total>size:
                    raise ValueError('Download excedeu tamanho fixado.')
                digest.update(chunk)
                out.write(chunk)
        if total!=size or digest.hexdigest()!=expected:
            raise ValueError('SHA-256 do relay divergente.')
        stage=tmp/'ready'
        stage.mkdir(mode=0o700)
        if windows:
            with zipfile.ZipFile(archive) as z:
                member=z.getinfo('frp_0.72.0_windows_amd64/frpc.exe')
                if member.is_dir() or not 0<member.file_size<=64*1024*1024:
                    raise ValueError('Executável do relay inválido.')
                with z.open(member) as source,(stage/'frpc.exe').open('xb') as out:
                    shutil.copyfileobj(source,out)
            stage.rename(directory)
            return directory
        with tarfile.open(archive,'r:gz') as tar:
            for name in ('frpc','frps'):
                member=tar.getmember('frp_0.72.0_linux_amd64/'+name)
                if not member.isfile() or not 0<member.size<=64*1024*1024:
                    raise ValueError('Executável do relay inválido.')
                with tar.extractfile(member) as source, (stage/name).open('xb') as out:
                    shutil.copyfileobj(source,out)
                (stage/name).chmod(0o700)
        stage.rename(directory)
    return directory

def validate_token(token):
    if not isinstance(token,str) or not re.fullmatch(r'[A-Za-z0-9_-]{43,128}',token):
        raise ValueError('Use um token aleatório de pelo menos 32 bytes, codificado em base64url.')
    return token

def endpoint(value):
    # IPv4 or DNS name; no URL, shell syntax or embedded ports.
    try:
        return str(ipaddress.IPv4Address(value))
    except ValueError:
        if not isinstance(value,str) or not re.fullmatch(r'(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?',value):
            raise ValueError('Endereço do relay inválido.') from None
        return value

def existing_file(path):
    path=Path(path).resolve()
    if not path.is_file():
        raise ValueError('Arquivo de TLS não encontrado.')
    return str(path)

def server_config(token,certificate,key,*,bind='0.0.0.0',port=BIND_PORT):
    return {'bindAddr':str(ipaddress.IPv4Address(bind)), 'bindPort':port,
            'proxyBindAddr':str(ipaddress.IPv4Address(bind)),
            'auth':{'method':'token','token':validate_token(token)},
            'transport':{'tls':{'force':True,'certFile':existing_file(certificate),
                                'keyFile':existing_file(key)}},
            'allowPorts':[{'single':p} for p in sorted({p for _,p in PORTS})],
            'maxPortsPerClient':len(PORTS),
            'log':{'to':'console','level':'warn'}}

def client_config(server,token,ca,*,port=BIND_PORT):
    server=endpoint(server)
    return {'serverAddr':server,'serverPort':port,
            'auth':{'method':'token','token':validate_token(token)},
            'transport':{'tls':{'enable':True,'trustedCaFile':existing_file(ca),'serverName':server}},
            'log':{'to':'console','level':'warn'},
            'proxies':[{'name':f'doencaplay-{proto}-{p}','type':proto,'localIP':'127.0.0.1',
                        'localPort':p,'remotePort':p} for proto,p in PORTS]}

def write_config(path,config):
    path=Path(path)
    path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.relay-')
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as out:
            json.dump(config,out,indent=2)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return path

def start_client(server,token,ca,*,port=BIND_PORT):
    """Explicitly called by an operator, only after managed game host is running."""
    if not streaming.local_host_running():
        raise RuntimeError('Inicie o servidor de jogo antes do relay.')
    directory=install()
    conf=write_config(components.root().parent/'relay'/'client.json',client_config(server,token,ca,port=port))
    return external.popen([str(directory/'frpc'),'-c',str(conf)])
