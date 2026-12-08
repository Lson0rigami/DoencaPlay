"""Candidate discovery and bounded direct connection race.
IPv6 is optional; no firewall changes and no claim of NAT traversal.
"""
import concurrent.futures
import http.client
import ipaddress
import json
import shutil
import socket
import subprocess
import sys
import time
from xml.etree.ElementTree import ParseError
from . import external, portmap, network

def public_v6(value):
    ip=ipaddress.IPv6Address(value)
    if not ip.is_global or ip not in ipaddress.IPv6Network('2000::/3') or ip.scope_id or ip.sixtofour or ip.teredo:
        raise ValueError('IPv6 global inválido.')
    return str(ip)

def public_address(value):
    from .hosting import public_ip
    try:
        return public_ip(value)
    except ValueError:
        return public_v6(value)

def global_v6():
    # Ask the kernel which source it would use for the Internet. Connecting a
    # UDP socket selects a route locally; we don't send a datagram.
    preferred = None
    try:
        with socket.socket(socket.AF_INET6, socket.SOCK_DGRAM) as sock:
            sock.connect(('2001:4860:4860::8888', 53))
            preferred = public_v6(sock.getsockname()[0])
    except (OSError, ValueError):
        pass
    values=[]
    listed = False
    try:
        if sys.platform.startswith('linux') and shutil.which('ip'):
            result=external.run(['ip','-j','-6','addr','show','up','scope','global'],timeout=3)
            if result.returncode==0:
                for interface in json.loads(result.stdout):
                    for row in interface.get('addr_info',[]):
                        if row.get('family')=='inet6' and not any(row.get(k) for k in ('tentative','dadfailed','deprecated')) and row.get('preferred_life_time',1)!=0:
                            values.append(row.get('local',''))
                listed = True
        elif sys.platform=='win32' and shutil.which('powershell.exe'):
            result=external.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',
                'Get-NetIPAddress -AddressFamily IPv6 -AddressState Preferred | Select-Object -ExpandProperty IPAddress | ConvertTo-Json -Compress'],timeout=5)
            if result.returncode==0:
                rows=json.loads(result.stdout.decode('utf-8-sig'))
                values=[rows] if isinstance(rows,str) else rows or []
                listed = True
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    result=[]
    for value in values:
        try:
            ip=public_v6(value)
            if ip not in result:
                result.append(ip)
        except (ValueError,TypeError):
            continue
    if preferred and (preferred in result or not listed):
        result = [preferred] + [ip for ip in result if ip != preferred]
    return tuple(result[:2])

def prepare_direct():
    v6=global_v6()
    try:
        address,lease=portmap.prepare()
        return address,lease,v6,''
    except (OSError, ValueError, portmap.MappingError, http.client.HTTPException, ParseError, subprocess.TimeoutExpired) as exc:
        return None,None,v6,str(exc) or type(exc).__name__

def select(candidates,app,paired):
    """Try independent candidate addresses concurrently, with one bounded retry.
    Checks TCP only; pairing/video still need validation.
    """
    if not 1<=len(candidates)<=3:
        raise ValueError('Quantidade de rotas inválida.')
    def probe(candidate):
        address,direct=candidate
        best = {47989: False, 47984: False}
        for attempt in range(2):
            try:
                ports=network.check_host(address,direct)
            except (OSError,ValueError):
                ports={47989:False,47984:False}
            if all(ports.values()):
                return address, direct, ports
            if sum(ports.values()) > sum(best.values()):
                best = ports
            if not attempt:
                time.sleep(.25)
        return address,direct,best
    # Each task has a bounded timeout; cancel queued tasks on first valid result.
    executor=concurrent.futures.ThreadPoolExecutor(max_workers=len(candidates))
    try:
        futures=[executor.submit(probe,candidate) for candidate in candidates]
        best_ports = {47989: False, 47984: False}
        for future in concurrent.futures.as_completed(futures):
            address,direct,ports=future.result()
            if all(ports.values()):
                return address,app,direct,paired,ports
            if sum(ports.values()) > sum(best_ports.values()):
                best_ports = ports
        return None,app,any(d for _,d in candidates),paired,best_ports
    finally:
        executor.shutdown(wait=False,cancel_futures=True)
