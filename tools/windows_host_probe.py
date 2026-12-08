"""Check actual downloaded Windows host executable and isolated profile.
No claim of desktop capture or virtual input on a CI runner.
"""
import os
import tempfile
from unittest.mock import patch
from doencaplay import components, hosting, external
from pathlib import Path

with tempfile.TemporaryDirectory() as tmp:
    with patch.dict(os.environ,{'LOCALAPPDATA':tmp}):
        components.install('sunshine')
        cmd=components.command('sunshine')
        assert cmd and Path(cmd[0]).name.lower()=='sunshine.exe'
        result=external.run(cmd+['--version'],timeout=45,cwd=str(Path(cmd[0]).parent))
        assert result.returncode==0,(result.stdout,result.stderr)
        profile=hosting.profile(video_mode='windows-software')
        data=profile.read_text()
        assert 'capture = ddx' in data and 'encoder = software' in data
        assert 'origin_web_ui_allowed = pc' in data
        print('PASS: real Windows Sunshine executable version and isolated profile. No streaming claim.')
