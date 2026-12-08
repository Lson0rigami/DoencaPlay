"""Produce a distributable ZIP and SHA-256 manifest from the portable build."""
import hashlib
from pathlib import Path
import sys
import zipfile
from doencaplay import __version__

def build(platform):
    source = Path('dist/Doencaplay')
    target = Path('packages')
    target.mkdir(exist_ok=True)
    archive = target / f'Doencaplay-{platform}-{__version__}.zip'
    executable = source / ('Doencaplay.exe' if platform == 'windows' else 'Doencaplay')
    if not executable.is_file():
        raise FileNotFoundError(executable)
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as out:
        for item in sorted(source.rglob('*')):
            if item.is_file():
                out.write(item, Path('Doencaplay') / item.relative_to(source))
        installers = ('install/windows-install.ps1', 'install/INSTALAR-WINDOWS.cmd') if platform == 'windows' else ('install/linux-install.sh',)
        for item in installers:
            out.write(item, Path('Doencaplay') / Path(item).name)
        for item in ('README.md', 'docs/first-play.md', 'docs/portable.md', 'docs/install.md', 'docs/chat.md', 'docs/direct-connection.md'):
            out.write(item, Path('Doencaplay') / item)
    digest = hashlib.sha256()
    with archive.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            digest.update(chunk)
    archive.with_suffix('.zip.sha256').write_text(f'{digest.hexdigest()}  {archive.name}\n', encoding='ascii')
    print(archive)

if __name__ == '__main__':
    build(sys.argv[1])
