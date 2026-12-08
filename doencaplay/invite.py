"""Manual invitation descriptors. Not credentials, discovery or authorization."""
import base64
import binascii
import json
from .streaming import private_ip

PREFIX = 'DP1-'
LEGACY_PREFIX = 'LP1-'
MAX_CODE = 768


def validate_app(app):
    if not isinstance(app, str) or not app.strip() or app.startswith('-') or len(app) > 128 or any(ord(c) < 32 for c in app):
        raise ValueError('Nome de aplicativo inválido')
    return app


def encode(host, app='Desktop'):
    payload = json.dumps({'host': private_ip(host), 'app': validate_app(app)},
                         ensure_ascii=True, separators=(',', ':')).encode()
    code = PREFIX + base64.urlsafe_b64encode(payload).decode().rstrip('=')
    if len(code) > MAX_CODE:
        raise ValueError('Convite muito grande')
    return code


def decode(code):
    code = code.strip()
    if not code.startswith((PREFIX, LEGACY_PREFIX)) or len(code) > MAX_CODE:
        raise ValueError('Convite Doencaplay inválido')
    data = code[len(PREFIX) if code.startswith(PREFIX) else len(LEGACY_PREFIX):]
    try:
        raw = base64.b64decode(data + '=' * (-len(data) % 4), altchars=b'-_', validate=True)
        obj = json.loads(raw)
        if not isinstance(obj, dict) or set(obj) != {'host', 'app'}:
            raise ValueError()
        if not isinstance(obj['host'], str):
            raise ValueError()
        return private_ip(obj['host']), validate_app(obj['app'])
    except (ValueError, TypeError, UnicodeError, binascii.Error, RecursionError):
        raise ValueError('Convite Doencaplay inválido') from None


DIRECT_PREFIX = 'DP2-'

def encode_direct(host, app='Desktop'):
    from .hosting import public_ip
    payload = json.dumps({'host': public_ip(host), 'app': validate_app(app)},
                         ensure_ascii=True,separators=(',',':')).encode()
    code = DIRECT_PREFIX + base64.urlsafe_b64encode(payload).decode().rstrip('=')
    if len(code)>MAX_CODE:
        raise ValueError('Convite muito grande')
    return code

def decode_any(code):
    code = code.strip()
    if not code.startswith(DIRECT_PREFIX):
        host, app = decode(code)
        return host, app, False
    from .hosting import public_ip
    if len(code)>MAX_CODE:
        raise ValueError('Convite direto inválido')
    try:
        data = code[len(DIRECT_PREFIX):]
        obj = json.loads(base64.b64decode(data+'='*(-len(data)%4),altchars=b'-_',validate=True))
        if not isinstance(obj,dict) or set(obj) != {'host','app'} or not isinstance(obj['host'],str):
            raise ValueError()
        return public_ip(obj['host']),validate_app(obj['app']),True
    except (ValueError,TypeError,UnicodeError,binascii.Error,RecursionError):
        raise ValueError('Convite direto inválido') from None


ROUTES_PREFIX='DP3-'

def encode_routes(addresses,app='Desktop'):
    from .routes import public_address
    values=list(dict.fromkeys(public_address(a) for a in addresses))
    if not 1<=len(values)<=3:
        raise ValueError('Convite deve ter de uma a três rotas.')
    payload=json.dumps({'hosts':values,'app':validate_app(app)},separators=(',',':')).encode()
    code=ROUTES_PREFIX+base64.urlsafe_b64encode(payload).decode().rstrip('=')
    if len(code)>MAX_CODE:
        raise ValueError('Convite muito grande.')
    return code

def decode_routes(code):
    from .routes import public_address
    code=code.strip()
    if not code.startswith(ROUTES_PREFIX):
        host,app,direct=decode_any(code)
        return [(host,direct)],app
    try:
        if len(code)>MAX_CODE:
            raise ValueError()
        raw=code[len(ROUTES_PREFIX):]
        obj=json.loads(base64.b64decode(raw+'='*(-len(raw)%4),altchars=b'-_',validate=True))
        if not isinstance(obj,dict) or set(obj)!={'hosts','app'} or not isinstance(obj['hosts'],list) or not 1<=len(obj['hosts'])<=3:
            raise ValueError()
        if not all(isinstance(a,str) for a in obj['hosts']):
            raise ValueError()
        values=[public_address(a) for a in obj['hosts']]
        if len(set(values))!=len(values):
            raise ValueError()
        return [(a,True) for a in values],validate_app(obj['app'])
    except (ValueError,TypeError,UnicodeError,binascii.Error,RecursionError,AttributeError):
        raise ValueError('Convite de rotas inválido.') from None


QUICK_PREFIX='DP4-'
QUICK_TTL=600

def validate_pin(pin):
    if not isinstance(pin,str) or len(pin)!=4 or not pin.isascii() or not pin.isdigit():
        raise ValueError('Credencial interna inválida.')
    return pin

def encode_quick(descriptor,pin):
    # Existing DP1/2/3 descriptor, not an administrative credential.
    decode_routes(descriptor)
    payload=json.dumps({'route':descriptor,'p':validate_pin(pin)},separators=(',',':')).encode()
    code=QUICK_PREFIX+base64.urlsafe_b64encode(payload).decode().rstrip('=')
    if len(code)>MAX_CODE:
        raise ValueError('Convite muito grande.')
    return code

def decode_join(code):
    code=code.strip()
    if not code.startswith(QUICK_PREFIX):
        candidates,app=decode_routes(code)
        return candidates,app,None
    try:
        if len(code)>MAX_CODE:
            raise ValueError()
        raw=code[len(QUICK_PREFIX):]
        obj=json.loads(base64.b64decode(raw+'='*(-len(raw)%4),altchars=b'-_',validate=True))
        if not isinstance(obj,dict) or set(obj)!={'route','p'} or not isinstance(obj['route'],str):
            raise ValueError()
        candidates,app=decode_routes(obj['route'])
        return candidates,app,validate_pin(obj['p'])
    except (ValueError,TypeError,UnicodeError,binascii.Error,RecursionError,AttributeError):
        raise ValueError('Convite privado inválido.') from None
