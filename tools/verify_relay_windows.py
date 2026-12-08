import tempfile
from pathlib import Path
import subprocess
from doencaplay import relay

with tempfile.TemporaryDirectory() as tmp:
    path=relay.install(Path(tmp)/'relay')/'frpc.exe'
    result=subprocess.run([str(path),'--version'],capture_output=True,check=True,timeout=15)
    assert b'0.72.0' in result.stdout
    print('PASS: verified Windows relay executable starts.')
