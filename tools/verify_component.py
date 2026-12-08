"""Download the pinned upstream component into an ephemeral user data folder; never execute it."""
import tempfile
import os
import sys
from unittest.mock import patch
from doencaplay import components

names = ('sunshine','moonlight')
with tempfile.TemporaryDirectory() as tmp:
    variable = 'LOCALAPPDATA' if sys.platform == 'win32' else 'XDG_DATA_HOME'
    with patch.dict(os.environ, {variable:tmp}):
        for name in names:
            print(components.install(name),flush=True)
            assert components.command(name), 'Installed executable missing'
            print('Verified pinned official component:',components.spec(name),flush=True)
