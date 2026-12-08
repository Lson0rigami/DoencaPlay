"""Small, optional, TLS-protected text room on the player's own PC."""
import base64
from collections import deque
import hashlib
import hmac
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import re
import secrets
import ssl
import threading
import time

from . import components, hosting, streaming

PORT = 48020
PREFIX = 'DPCHAT1-'
MAX_BODY = 4096
MAX_RESPONSE = 262144
TOKEN_RE = re.compile(r'[A-Za-z0-9_-]{43}')
FP_RE = re.compile(r'[a-f0-9]{64}')

def clean(value, limit):
    if not isinstance(value,str) or not value.strip() or len(value)>limit or not all(c.isprintable() for c in value):
        raise ValueError('Texto inválido ou muito longo.')
    return value.strip()

def address(value):
    try:
        return streaming.private_ip(value)
    except ValueError:
        return hosting.public_ip(value)

def encode(host, token, fingerprint):
    if not TOKEN_RE.fullmatch(token) or not FP_RE.fullmatch(fingerprint):
        raise ValueError('Credencial de chat inválida.')
    data=json.dumps({'host':address(host),'token':token,'fp':fingerprint},separators=(',',':')).encode()
    return PREFIX+base64.urlsafe_b64encode(data).decode().rstrip('=')

def decode(code):
    try:
        code=code.strip()
        if not code.startswith(PREFIX) or len(code)>512:
            raise ValueError()
        raw=code[len(PREFIX):]
        obj=json.loads(base64.b64decode(raw+'='*(-len(raw)%4),altchars=b'-_',validate=True))
        if not isinstance(obj,dict) or set(obj)!={'host','token','fp'}:
            raise ValueError()
        if not all(isinstance(v,str) for v in obj.values()):
            raise ValueError()
        if not TOKEN_RE.fullmatch(obj['token']) or not FP_RE.fullmatch(obj['fp']):
            raise ValueError()
        return address(obj['host']),obj['token'],obj['fp']
    except (ValueError,TypeError,UnicodeError,RecursionError):
        raise ValueError('Convite de chat inválido.') from None

class Room:
    def __init__(self):
        self.guest_token=secrets.token_urlsafe(32)
        self.host_token=secrets.token_urlsafe(32)
        self.history=deque(maxlen=100)
        self.sequence=0
        self.lock=threading.Lock()
        self.last=deque()
    def role(self, token):
        if not isinstance(token,str) or not TOKEN_RE.fullmatch(token):
            return None
        if hmac.compare_digest(token,self.host_token):
            return 'host'
        if hmac.compare_digest(token,self.guest_token):
            return 'guest'
        return None
    def post(self, role, name, message):
        if role not in ('host','guest'):
            raise ValueError('Não autorizado.')
        name='Host' if role=='host' else clean(name,24)
        message=clean(message,400)
        with self.lock:
            now=time.monotonic()
            while self.last and now-self.last[0]>1:
                self.last.popleft()
            if len(self.last)>=8:
                raise ValueError('Muitas mensagens. Tente novamente.')
            self.last.append(now)
            self.sequence+=1
            self.history.append({'id':self.sequence,'role':role,'name':name,
                                 'message':message,'time':time.strftime('%H:%M')})
    def messages(self):
        with self.lock:
            return list(self.history)

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass
    def reply(self,status,data):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Connection','close')
        self.end_headers()
        self.wfile.write(body)
    def auth(self):
        token=self.headers.get('Authorization','')
        return self.server.room.role(token[7:]) if token.startswith('Bearer ') else None
    def do_GET(self):
        if self.path!='/messages':
            return self.reply(404,{})
        if not self.auth():
            return self.reply(403,{})
        self.reply(200,{'messages':self.server.room.messages()})
    def do_POST(self):
        if self.path!='/messages':
            return self.reply(404,{})
        role=self.auth()
        if not role:
            return self.reply(403,{})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=MAX_BODY or self.headers.get('Transfer-Encoding'):
                raise ValueError()
            obj=json.loads(self.rfile.read(size))
            if not isinstance(obj,dict) or set(obj)!={'name','message'}:
                raise ValueError()
            self.server.room.post(role,obj['name'],obj['message'])
        except (ValueError,TypeError,UnicodeError,RecursionError):
            return self.reply(400,{'error':'Mensagem inválida ou limite de envio atingido.'})
        self.reply(200,{'ok':True})

class TLSServer(HTTPServer):
    allow_reuse_address=True
    def get_request(self):
        sock,peer=super().get_request()
        sock.settimeout(3)
        try:
            return self.context.wrap_socket(sock,server_side=True),peer
        except (OSError,ssl.SSLError):
            sock.close()
            raise

class ChatServer:
    def __init__(self, bind='0.0.0.0', port=PORT, directory=None):
        directory=directory or components.root().parent/'host'/'credentials'
        cert=directory/'cacert.pem'
        key=directory/'cakey.pem'
        self.fingerprint=hashlib.sha256(ssl.PEM_cert_to_DER_cert(cert.read_text(encoding='ascii'))).hexdigest()
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version=ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(str(cert),str(key))
        self.room=Room()
        self.server=TLSServer((bind,port),Handler)
        self.server.context=ctx
        self.server.room=self.room
        self.port=self.server.server_port
        self.thread=threading.Thread(target=self.server.serve_forever,kwargs={'poll_interval':.2},daemon=True)
        self.thread.start()
        self.closed=False
    def invitation(self,host):
        return encode(host,self.room.guest_token,self.fingerprint)
    def close(self):
        if self.closed:
            return
        self.closed=True
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=4)

class Client:
    def __init__(self,host,token,fingerprint,port=PORT):
        self.host=address(host)
        if not TOKEN_RE.fullmatch(token) or not FP_RE.fullmatch(fingerprint):
            raise ValueError('Credencial inválida.')
        self.token=token
        self.fingerprint=fingerprint
        self.port=port
    def request(self,method,data=None):
        ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname=False
        ctx.verify_mode=ssl.CERT_NONE
        ctx.minimum_version=ssl.TLSVersion.TLSv1_2
        conn=http.client.HTTPSConnection(self.host,self.port,context=ctx,timeout=4)
        try:
            conn.connect()
            actual=hashlib.sha256(conn.sock.getpeercert(binary_form=True)).hexdigest()
            if not hmac.compare_digest(actual,self.fingerprint):
                raise ValueError('Certificado do chat diferente do convite.')
            conn.request(method,'/messages',body=json.dumps(data,ensure_ascii=True).encode() if data is not None else None,
                         headers={'Authorization':'Bearer '+self.token,'Content-Type':'application/json'})
            res=conn.getresponse()
            raw=res.read(MAX_RESPONSE+1)
            if res.status!=200 or len(raw)>MAX_RESPONSE:
                raise ValueError('Chat recusou a solicitação. Confira o convite ou limite de envio.')
            obj=json.loads(raw)
            if not isinstance(obj,dict):
                raise ValueError('Resposta inválida.')
            return obj
        finally:
            conn.close()
    def messages(self):
        rows=self.request('GET').get('messages')
        if not isinstance(rows,list) or len(rows)>100:
            raise ValueError('Histórico inválido.')
        for row in rows:
            if not isinstance(row,dict) or row.get('role') not in ('host','guest') or type(row.get('id')) is not int:
                raise ValueError('Mensagem inválida.')
            clean(row.get('name'),24)
            clean(row.get('message'),400)
            clean(row.get('time'),16)
        return rows
    def send(self,name,message):
        clean(name,24)
        clean(message,400)
        self.request('POST',{'name':name,'message':message})
