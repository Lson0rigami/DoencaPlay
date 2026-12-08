"""Authenticated local Sunshine API. Verify the managed certificate before sending secrets."""
import base64
import hmac
import http.client
import json
import re
import ssl
from . import components

MAX_RESPONSE = 65536

def request(username, password, method='GET', payload=None):
    cert = components.root().parent / 'host' / 'credentials' / 'cacert.pem'
    expected = ssl.PEM_cert_to_DER_cert(cert.read_text(encoding='ascii'))
    if not username or ':' in username or not password:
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
        auth = base64.b64encode(f'{username}:{password}'.encode()).decode('ascii')
        conn.request(method,'/api/pin',body=json.dumps(payload).encode() if payload is not None else None,
                     headers={'Authorization':'Basic '+auth,'Content-Type':'application/json'})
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
