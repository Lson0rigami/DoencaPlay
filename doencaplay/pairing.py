"""Authenticated local Sunshine API. Verify the managed certificate before sending secrets."""
import base64
import hmac
import http.client
import json
import re
import ssl
from . import components

MAX_RESPONSE = 65536

ROUTES = {('GET','/api/pin'),('POST','/api/pin'),('GET','/api/clients/list'),
          ('POST','/api/clients/unpair'),('POST','/api/password')}

def request(username, password, method='GET', payload=None, *, path='/api/pin', initial=False):
    if (method,path) not in ROUTES or (initial and (method,path)!=('POST','/api/password')):
        raise ValueError('Operação administrativa não permitida.')
    cert = components.root().parent / 'host' / 'credentials' / 'cacert.pem'
    expected = ssl.PEM_cert_to_DER_cert(cert.read_text(encoding='ascii'))
    if not initial and (not username or ':' in username or not password):
        raise ValueError('Informe usuário e senha do servidor local.')
    # Sunshine uses a self-signed certificate; match the exact local certificate,
    # before transmitting credentials. No redirects or proxies are used.
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    conn = http.client.HTTPSConnection('127.0.0.1',47990,timeout=40,context=context)
    try:
        conn.connect()
        if not hmac.compare_digest(conn.sock.getpeercert(binary_form=True),expected):
            raise ValueError('Certificado do servidor não corresponde ao perfil Doencaplay.')
        headers = {'Content-Type':'application/json', 'Origin':'https://127.0.0.1:47990'}
        if not initial:
            auth = base64.b64encode(f'{username}:{password}'.encode()).decode('ascii')
            headers['Authorization'] = 'Basic '+auth
        conn.request(method,path,body=json.dumps(payload).encode() if payload is not None else None,
                     headers=headers)
        response = conn.getresponse()
        if response.status != 200:
            raise ValueError(f'API local recusou a solicitação (HTTP {response.status}). Confira as credenciais e a versão do motor.')
        raw = response.read(MAX_RESPONSE+1)
        if len(raw)>MAX_RESPONSE:
            raise ValueError('Resposta do servidor excede limite.')
        data = json.loads(raw)
        if not isinstance(data,dict):
            raise ValueError('Resposta inválida do servidor.')
        return data
    finally:
        conn.close()

def pending(username,password):
    rows = request(username,password).get('pairings')
    if not isinstance(rows,list):
        raise ValueError('Motor não oferece a API de pareamento seletivo.')
    result = []
    for row in rows[:100]:
        if isinstance(row,dict) and isinstance(row.get('id'),str) and re.fullmatch('[0-9a-fA-F]{32}',row['id']):
            result.append({'id':row['id'],'name':str(row.get('name',''))[:128],
                           'address':str(row.get('address',''))[:128]})
    return result

def approve(username,password,pairing_id,pin,name):
    if not re.fullmatch('[0-9a-fA-F]{32}',pairing_id):
        raise ValueError('Solicitação inválida.')
    if not re.fullmatch('[0-9]{4}',pin):
        raise ValueError('O PIN deve conter quatro dígitos.')
    if not name.strip() or len(name.encode('utf-8'))>128 or any(ord(c)<32 for c in name):
        raise ValueError('Nome do convidado inválido.')
    return request(username,password,'POST',{'pairing_id':pairing_id,'pin':pin,'name':name}).get('status') is True


def setup_admin(username,password):
    if not re.fullmatch(r'[A-Za-z0-9_.-]{1,40}',username):
        raise ValueError('Usuário: use letras, números, ponto, hífen ou sublinhado.')
    if len(password)<12 or len(password)>128 or any(ord(c)<32 for c in password):
        raise ValueError('A senha deve ter 12 a 128 caracteres, sem caracteres de controle.')
    payload={'currentUsername':'','currentPassword':'','newUsername':username,
             'newPassword':password,'confirmNewPassword':password}
    # No credentials are sent for an existing account; upstream refuses this
    # if an administrator has already been configured.
    return request('','','POST',payload,path='/api/password',initial=True).get('status') is True

def clients(username,password):
    data=request(username,password,path='/api/clients/list')
    rows=data.get('named_certs')
    if data.get('status') is not True or not isinstance(rows,list):
        raise ValueError('Lista de convidados indisponível neste motor.')
    result=[]
    for row in rows[:200]:
        if not isinstance(row,dict):
            continue
        uid=row.get('uuid')
        if isinstance(uid,str) and re.fullmatch(r'[A-Za-z0-9_-]{1,128}',uid):
            result.append({'uuid':uid,'name':str(row.get('name') or 'Sem nome')[:128],
                           'enabled':row.get('enabled',True) is True})
    return result

def revoke(username,password,uid):
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',uid):
        raise ValueError('Identificador inválido.')
    return request(username,password,'POST',{'uuid':uid},path='/api/clients/unpair').get('status') is True
