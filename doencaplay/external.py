"""Launch system programs without inheriting PyInstaller's private library paths."""
import os
import subprocess
import sys
import threading
from contextlib import contextmanager

_lock = threading.RLock()

def environment():
    env = os.environ.copy()
    if getattr(sys, 'frozen', False) and sys.platform.startswith('linux'):
        if 'LD_LIBRARY_PATH_ORIG' in env:
            env['LD_LIBRARY_PATH'] = env.pop('LD_LIBRARY_PATH_ORIG')
        else:
            env.pop('LD_LIBRARY_PATH', None)
    return env

@contextmanager
def dll_scope():
    if getattr(sys, 'frozen', False) and sys.platform == 'win32':
        import ctypes
        with _lock:
            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            set_dir = kernel.SetDllDirectoryW
            set_dir.argtypes = [ctypes.c_wchar_p]
            set_dir.restype = ctypes.c_int
            if not set_dir(None):
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                yield
            finally:
                set_dir(getattr(sys, '_MEIPASS', None))
    else:
        yield

def popen(cmd, **kwargs):
    with dll_scope():
        return subprocess.Popen(cmd, shell=False, env=environment(), **kwargs)

def run(cmd, timeout=3, **kwargs):
    with dll_scope():
        process = subprocess.Popen(cmd, shell=False, env=environment(),
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kwargs)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.kill()
        process.communicate()
        raise
    return subprocess.CompletedProcess(cmd, process.returncode, stdout, stderr)
