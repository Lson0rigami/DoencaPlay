"""Validate produced ZIP, checksum and installation entrypoints."""
from pathlib import Path
import hashlib
import sys
import zipfile
from doencaplay import __version__

def verify(platform):
    archive=Path('packages')/f'Doencaplay-{platform}-{__version__}.zip'
    digest=hashlib.sha256()
    with archive.open('rb') as f:
        for data in iter(lambda:f.read(1024*1024),b''):
            digest.update(data)
    expected=archive.with_suffix('.zip.sha256').read_text().split()[0]
    assert digest.hexdigest()==expected,'Checksum mismatch'
    required={'Doencaplay/README.md','Doencaplay/docs/install.md','Doencaplay/docs/direct-connection.md'}
    if platform=='windows':
        required.update({'Doencaplay/Doencaplay.exe','Doencaplay/INSTALAR-WINDOWS.cmd','Doencaplay/windows-install.ps1'})
    else:
        required.update({'Doencaplay/Doencaplay','Doencaplay/linux-install.sh'})
    with zipfile.ZipFile(archive) as z:
        assert required<=set(z.namelist()),'Missing installation files'
        assert z.testzip() is None,'Corrupt entry'
    print('PASS: package integrity and installation files')

if __name__=='__main__':
    verify(sys.argv[1])
