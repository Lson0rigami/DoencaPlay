"""Read-only local diagnostics; no network requests or privileged operations."""
import json
import os
import platform
import shutil
import sys
from . import __version__, streaming


def available_engine(name):
    try:
        streaming.engine_command(name)
        return True
    except OSError:
        return False


def render_nodes_available():
    try:
        return any(name.startswith('renderD') for name in os.listdir('/dev/dri'))
    except OSError:
        return False


def report():
    try:
        import tkinter
        tk = True
    except ImportError:
        tk = False
    result = {
        'doencaplay': __version__,
        'platform': platform.system(),
        'python': platform.python_version(),
        'tk_available': tk,
        'moonlight_detected': available_engine('moonlight'),
        'tailscale_cli_detected': bool(shutil.which('tailscale')),
    }
    if sys.platform.startswith('linux'):
        result.update({
            'session_type': os.environ.get('XDG_SESSION_TYPE', 'unknown'),
            'sunshine_detected': available_engine('sunshine'),
            'uinput_exists': os.path.exists('/dev/uinput'),
            'uinput_writable': os.access('/dev/uinput', os.W_OK),
            'vainfo_detected': bool(shutil.which('vainfo')),
            'render_nodes': render_nodes_available(),
            'local_admin_port_open': streaming.local_host_running(),
        })
    return result


def main():
    print(json.dumps(report(), indent=2, ensure_ascii=False))
    print('Diagnóstico de disponibilidade; não certifica funcionamento ou desempenho.')

if __name__ == '__main__':
    main()
