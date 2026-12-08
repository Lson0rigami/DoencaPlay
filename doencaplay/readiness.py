"""Read-only checks for common Linux host prerequisites."""
import os
import sys
import ctypes.util
from . import network

def host_checks():
    if sys.platform=='win32':
        return {'supported':True,'issues':['Host Windows experimental: confira sessão gráfica, driver de controles virtuais compatível e firewall. Não será instalado driver automaticamente.'], 'addresses':network.local_addresses()}
    if not sys.platform.startswith('linux'):
        return {'supported':False,'issues':['Hospedagem disponível no Linux e Windows.']}
    issues=[]
    if not (os.environ.get('DISPLAY') or os.environ.get('WAYLAND_DISPLAY')):
        issues.append('Nenhuma sessão gráfica detectada.')
    if not os.access('/dev/uinput',os.W_OK):
        issues.append('Sem acesso a /dev/uinput: controles virtuais podem falhar.')
    if not ctypes.util.find_library('pipewire-0.3'):
        issues.append('Biblioteca PipeWire não encontrada. No Arch, confira o pacote libpipewire.')
    for library,label in [('OpenGL','OpenGL (libOpenGL.so.0)'),('EGL','EGL (libEGL.so.1)')]:
        if not ctypes.util.find_library(library):
            issues.append(f'Biblioteca {label} não encontrada. No Arch, confira libglvnd.')
    addresses=network.local_addresses()
    if not addresses:
        issues.append('Nenhum IPv4 privado encontrado. Confira a rede.')
    return {'supported':True,'issues':issues,'addresses':addresses}

def route_summary(local, public, wan=''):
    from . import nat
    from .hosting import public_ip
    address=public_ip(public)
    return {'address':address,'local':local,'summary':nat.classify(address,wan),
            'reachable':None}
