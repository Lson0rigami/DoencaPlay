"""Read local private IPv4 addresses and probe one explicitly selected host."""
import ipaddress
import json
import shutil
import socket
import subprocess
import sys
from . import external, streaming

def usable(value):
    try:
        address = streaming.private_ip(value)
        return None if ipaddress.IPv4Address(address).is_loopback else address
    except (ValueError, AttributeError):
        return None

def local_addresses():
    result = {}
    tailscale = shutil.which('tailscale')
    if tailscale:
        try:
            cmd = external.run([tailscale,'ip','-4'], timeout=3)
            if cmd.returncode == 0:
                for line in cmd.stdout.decode(errors='replace').splitlines():
                    address = usable(line)
                    if address:
                        result[address] = 'Tailscale'
        except (OSError, subprocess.TimeoutExpired):
            pass
    if sys.platform.startswith('linux') and shutil.which('ip'):
        try:
            cmd = external.run([shutil.which('ip'), '-j', '-4', 'addr', 'show', 'up'], timeout=3)
            if cmd.returncode == 0:
                for interface in json.loads(cmd.stdout):
                    for info in interface.get('addr_info', []):
                        address = usable(info.get('local'))
                        if address:
                            result.setdefault(address, interface.get('ifname', 'Rede local'))
        except (OSError, ValueError, subprocess.TimeoutExpired):
            pass
    else:
        try:
            for entry in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
                address = usable(entry[4][0])
                if address:
                    result.setdefault(address, 'Rede local')
        except OSError:
            pass
    return list(result.items())

def check_host(value, direct=False):
    if direct:
        from .routes import public_address
        address = public_address(value)
    else:
        address = streaming.private_ip(value)
    results = {}
    for port in (47989, 47984):
        try:
            with socket.create_connection((address, port), timeout=1.5):
                results[port] = True
        except OSError:
            results[port] = False
    return results
