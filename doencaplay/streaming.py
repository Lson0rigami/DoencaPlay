"""Launch separately installed streaming engines, without changing their settings."""
import argparse
import ipaddress
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import webbrowser
from . import external, components

SUNSHINE_UI = 'https://localhost:47990'
SUNSHINE_FLATPAK = 'dev.lizardbyte.app.Sunshine'
MOONLIGHT_FLATPAK = 'com.moonlight_stream.Moonlight'


def private_ip(value):
    ip = ipaddress.IPv4Address(value.strip())
    networks = tuple(map(ipaddress.IPv4Network, ('100.64.0.0/10', '10.0.0.0/8',
                     '172.16.0.0/12', '192.168.0.0/16', '127.0.0.0/8')))
    if not any(ip in network for network in networks):
        raise ValueError('Use o IPv4 privado do host (Tailscale ou LAN).')
    return str(ip)


def engine_command(name):
    if name not in ('sunshine', 'moonlight'):
        raise ValueError('Motor desconhecido')
    managed = components.command(name)
    if managed:
        return managed
    candidates = ('sunshine', 'sunshine.exe') if name == 'sunshine' else ('moonlight', 'moonlight-qt', 'Moonlight.exe')
    for executable in candidates:
        path = shutil.which(executable)
        if path:
            return [path]
    if sys.platform == 'win32':
        for env in ('ProgramFiles', 'ProgramFiles(x86)'):
            root = os.environ.get(env)
            if root:
                for directory in (('Sunshine','Sunshine/bin') if name=='sunshine' else ('Moonlight Game Streaming','Moonlight')):
                    path = Path(root) / directory / (name+'.exe')
                    if path.is_file():
                        return [str(path)]
    if sys.platform.startswith('linux'):
        flatpak = shutil.which('flatpak')
        app_id = SUNSHINE_FLATPAK if name == 'sunshine' else MOONLIGHT_FLATPAK
        if flatpak:
            try:
                result = external.run([flatpak, 'info', app_id], timeout=3)
                if result.returncode == 0:
                    return [flatpak, 'run', app_id]
            except (OSError, subprocess.TimeoutExpired):
                pass
    raise FileNotFoundError(f'Instale {name} ou adicione seu executável ao PATH.')


def stream_command(host, app='Desktop'):
    host = private_ip(host)
    if not app.strip() or app.startswith('-') or len(app) > 128 or any(ord(c) < 32 for c in app):
        raise ValueError('Nome de aplicativo inválido')
    return engine_command('moonlight') + ['stream', host, app]


def local_host_running():
    # An occupied administration port may be an existing Sunshine instance.
    try:
        with socket.create_connection(('127.0.0.1', 47990), timeout=.4):
            return True
    except OSError:
        return False


def start_host():
    if not (sys.platform.startswith('linux') or sys.platform=='win32'):
        raise RuntimeError('Host disponível para Linux e Windows nesta alpha.')
    if local_host_running():
        raise RuntimeError('Porta local 47990 em uso. Se o Sunshine já estiver ativo, clique em Configurar; não inicie outra instância.')
    return external.popen(engine_command('sunshine'))


def open_client(host=None, app='Desktop'):
    cmd = stream_command(host, app) if host else engine_command('moonlight')
    return external.popen(cmd)


def main():
    parser = argparse.ArgumentParser(description='Doencaplay: Sunshine / Moonlight')
    subs = parser.add_subparsers(dest='command', required=True)
    subs.add_parser('host')
    subs.add_parser('configure')
    join = subs.add_parser('join')
    join.add_argument('host', nargs='?')
    join.add_argument('--app', default='Desktop')
    args = parser.parse_args()
    try:
        if args.command == 'configure':
            webbrowser.open(SUNSHINE_UI)
            return
        process = start_host() if args.command == 'host' else open_client(args.host, args.app)
        try:
            return process.wait()
        except KeyboardInterrupt:
            if process.poll() is None:
                process.terminate()
                process.wait(timeout=5)
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        parser.exit(1, f'Doencaplay: {exc}\n')

if __name__ == '__main__':
    sys.exit(main())


def quick_address(host,direct):
    if direct:
        from .routes import public_address
        return public_address(host)
    return private_ip(host)

def quick_pair_command(host,direct=False,*,pin=None):
    command=engine_command('moonlight')+['pair',quick_address(host,direct)]
    if pin is not None:
        from .invite import validate_pin
        command+=['--pin',validate_pin(pin)]
    return command

def quick_stream_command(host,app='Desktop',direct=False):
    from .invite import validate_app
    return engine_command('moonlight')+['stream',quick_address(host,direct),validate_app(app),
        '--720','--fps','30','--bitrate','4000','--video-codec','H.264','--multi-controller','--audio-on-host','--no-quit-after']

def quick_pair(host,direct=False,*,pin=None):
    return external.popen(quick_pair_command(host,direct,pin=pin))

def quick_stream(host,app='Desktop',direct=False):
    return external.popen(quick_stream_command(host,app,direct))
