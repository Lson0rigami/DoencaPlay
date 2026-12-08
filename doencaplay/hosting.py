"""Self-hosted streaming profile, with no central service or automatic port forwarding."""
import ipaddress
import os
from pathlib import Path
import tempfile
import sys
from . import components, external, streaming

REQUIRED = {'upnp':'disabled','origin_web_ui_allowed':'pc','wan_encryption_mode':'2',
            'lan_encryption_mode':'2','address_family':'ipv4','port':'47989',
            'keyboard':'disabled','mouse':'disabled','native_pen_touch':'disabled'}

def public_ip(value):
    ip = ipaddress.IPv4Address(value.strip())
    if not ip.is_global or ip.is_multicast or ip.is_reserved:
        raise ValueError('Informe um IPv4 público roteável, não o IP local ou CGNAT.')
    return str(ip)

VIDEO_MODES = {
    'windows-software': {'capture':'ddx','encoder':'software','hevc_mode':'1','av1_mode':'1','sw_preset':'ultrafast'},
    'kwin-software': {'capture':'kwin','encoder':'software','hevc_mode':'1','av1_mode':'1','sw_preset':'ultrafast'},
    'kwin-vaapi': {'capture':'kwin','encoder':'vaapi','hevc_mode':'1','av1_mode':'1'},
    'portal-software': {'capture':'portal','encoder':'software','hevc_mode':'1','av1_mode':'1','sw_preset':'ultrafast'},
    'x11-software': {'capture':'x11','encoder':'software','hevc_mode':'1','av1_mode':'1','sw_preset':'ultrafast'},
}
VIDEO_KEYS = {'capture','encoder','hevc_mode','av1_mode','sw_preset'}
VIDEO_LABELS = {
    'windows-software':'Windows • Compatibilidade (CPU)',
    'preserve':'Manter configuração atual',
    'kwin-software':'KDE Wayland • Compatibilidade (CPU)',
    'kwin-vaapi':'KDE Wayland • AMD/Intel (VA-API)',
    'portal-software':'Wayland • Portal (CPU)',
    'x11-software':'X11 • Compatibilidade (CPU)',
    'automatic':'Automático (todos os encoders)',
}

def available_video_modes():
    allowed=('preserve','windows-software','automatic') if sys.platform=='win32' else ('preserve','kwin-software','kwin-vaapi','portal-software','x11-software','automatic')
    return {key:VIDEO_LABELS[key] for key in allowed}

def recommended_video_mode():
    if sys.platform=='win32':
        return 'automatic'
    if os.environ.get('WAYLAND_DISPLAY') and 'kde' in os.environ.get('XDG_CURRENT_DESKTOP','').lower():
        return 'kwin-software'
    if os.environ.get('WAYLAND_DISPLAY'):
        return 'portal-software'
    return 'preserve'

def profile(directory=None, *, mouse=False, keyboard=False, video_mode='preserve', dual_stack=False):
    if video_mode not in VIDEO_LABELS:
        raise ValueError('Modo de vídeo inválido.')
    directory = Path(directory) if directory is not None else components.root().parent / 'host'
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    directory = directory.resolve()
    credentials = directory / 'credentials'
    credentials.mkdir(mode=0o700, exist_ok=True)
    settings = dict(REQUIRED, file_state=str(directory/'sunshine_state.json'),
                    credentials_file=str(directory/'sunshine_state.json'),
                    file_apps=str(directory/'apps.json'), log_path=str(directory/'sunshine.log'),
                    pkey=str(credentials/'cakey.pem'), cert=str(credentials/'cacert.pem'))
    if dual_stack:
        settings['address_family']='both'
    settings.update(mouse='enabled' if mouse else 'disabled',
                    keyboard='enabled' if keyboard else 'disabled',
                    controller='enabled', sunshine_name='Doencaplay')
    settings.update(VIDEO_MODES.get(video_mode,{}))
    apps = directory / 'apps.json'
    if not apps.exists():
        import json
        try:
            with apps.open('x',encoding='utf-8') as out:
                json.dump({'env':{},'apps':[{'name':'Desktop','cmd':'','detached':[],'prep-cmd':[]}]},out,indent=2)
        except FileExistsError:
            pass
    path = directory / 'sunshine.conf'
    existing = path.read_text(encoding='utf-8') if path.exists() else ''
    # Keep unrelated settings in the Doencaplay profile, not in external Sunshine config.
    managed_keys=set(settings)
    if video_mode!='preserve':
        managed_keys.update(VIDEO_KEYS)
    lines = [line for line in existing.splitlines()
             if line.split('=',1)[0].strip() not in managed_keys]
    lines.extend(f'{key} = {value}' for key,value in settings.items())
    fd, tmp = tempfile.mkstemp(prefix='host-',dir=directory)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as out:
            out.write('\n'.join(lines)+'\n')
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return path

def start(*, mouse=False, keyboard=False, video_mode='preserve', dual_stack=False):
    if not (sys.platform.startswith('linux') or sys.platform=='win32'):
        raise RuntimeError('Hospedagem disponível em Linux e Windows x64.')
    if video_mode not in available_video_modes():
        raise ValueError('Modo de vídeo incompatível com este sistema.')
    if streaming.local_host_running():
        raise RuntimeError('Já existe um servidor na porta 47990. Encerre-o antes de abrir o servidor Doencaplay.')
    cmd = streaming.engine_command('sunshine')
    if 'flatpak' in Path(cmd[0]).name:
        raise RuntimeError('Use o motor preparado pelo Doencaplay ou Sunshine nativo; o perfil isolado ainda não suporta Flatpak.')
    # AppImage can extract and run without FUSE; avoid requiring a separate install.
    if cmd[0].lower().endswith('.appimage'):
        cmd = cmd + ['--appimage-extract-and-run'] if not os.access('/dev/fuse', os.R_OK | os.W_OK) else cmd
    conf = profile(mouse=mouse,keyboard=keyboard,video_mode=video_mode,dual_stack=dual_stack)
    # Keep the loader's stderr even when the launcher has no terminal.
    log = conf.parent / 'startup.log'
    with log.open('wb') as output:
        return external.popen(cmd+[str(conf)], stdout=output, stderr=output, **({'cwd':str(Path(cmd[0]).parent)} if sys.platform=='win32' else {}))

def startup_problem(code):
    path = components.root().parent / 'host' / 'startup.log'
    try:
        with path.open('rb') as source:
            source.seek(0, os.SEEK_END)
            source.seek(max(0,source.tell()-16384))
            tail = source.read().decode('utf-8',errors='replace')
    except OSError:
        tail = ''
    import re
    missing = sorted(set(re.findall(r'([A-Za-z0-9_.+-]+\.so(?:\.[0-9]+)*): cannot open shared object file',tail)))
    if missing:
        return 'Bibliotecas ausentes: '+', '.join(missing)+'. Confira Verificar PC e o log local.'
    if code in (139,-11):
        return f'Motor travou (segmentation fault). Tente outro modo de vídeo em Hospedar. Log: {path}'
    return f'Servidor encerrou (código {code}). Confira o log local em {path}.'

def client_command(host, app):
    from .invite import validate_app
    return streaming.engine_command('moonlight')+['stream',streaming.quick_address(host,True),validate_app(app)]

def join(host, app):
    return external.popen(client_command(host,app))
