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
