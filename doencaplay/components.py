"""Opt-in installation of upstream portable engines into the user's data directory."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import stat
import ssl
import sys
import tempfile
from urllib.request import Request, urlopen
from urllib.parse import urlsplit
import zipfile

LIMIT = 512 * 1024 * 1024
SPECS = {
    ('win32','sunshine'): ('SunshineStream/Sunshine','v2026.914.233613','Sunshine-Windows-AMD64-lite.zip'),
    ('linux','moonlight'): ('moonlight-stream/moonlight-qt','v6.2.0','Moonlight-6.2.0-x86_64.AppImage'),
    ('linux','sunshine'): ('SunshineStream/Sunshine','v2026.914.233613',
                           'Sunshine_2026.914.233613_x86_64.AppImage'),
    ('win32','moonlight'): ('moonlight-stream/moonlight-qt','v6.2.0',
                            'MoonlightPortable-x64-6.2.0.zip'),
}

# SHA-256 and byte counts from the official GitHub release assets,
# reviewed at release time. Runtime downloads do not call the REST API.
PINS = {
    ('SunshineStream/Sunshine','v2026.914.233613','Sunshine-Windows-AMD64-lite.zip'): ('233008e46f4c0e501a586cbfd6c4fd4a4c0d414a0b5fc7f13c070eb92ec3824b',38060196),
    ('moonlight-stream/moonlight-qt','v6.2.0','Moonlight-6.2.0-x86_64.AppImage'): ('787b0dcbd42ae90620e76fb8d77d7c441ba6473a91c2d7fc3a0fc2466f992437',54032888),
    ('SunshineStream/Sunshine','v2026.914.233613','Sunshine_2026.914.233613_x86_64.AppImage'):
        ('6f80297a853bcf8cda114ff131b5c0a8c9a4d96a2a9c3dee1f04c39c54206846',43883000),
    ('moonlight-stream/moonlight-qt','v6.2.0','MoonlightPortable-x64-6.2.0.zip'):
        ('6f91d268b41ed5ca8066d9d7578dc403b8db190991ff48f00b1700465f8f7ebf',37242232),
}

def pinned_asset(repository, tag, asset):
    try:
        digest,size=PINS[(repository,tag,asset)]
    except KeyError:
        raise ValueError('Componente sem SHA-256 fixado; atualize o Doencaplay.') from None
    if not re.fullmatch(r'[a-f0-9]{64}',digest) or not 0<size<=LIMIT:
        raise ValueError('Metadados fixados inválidos.')
    return f'https://github.com/{repository}/releases/download/{tag}/{asset}',digest,size

def spec(name):
    if platform.machine().lower() not in ('amd64','x86_64'):
        raise ValueError('Preparação automática disponível apenas em x86_64.')
    try:
        return SPECS[('linux' if sys.platform.startswith('linux') else sys.platform, name)]
    except KeyError:
        raise ValueError('Componente indisponível para este sistema.') from None

def root():
    base = (os.environ.get('LOCALAPPDATA') if sys.platform == 'win32'
            else os.environ.get('XDG_DATA_HOME'))
    default = Path.home() / ('AppData/Local' if sys.platform == 'win32' else '.local/share')
    return (Path(base) if base else default) / 'Doencaplay' / 'components'

def target(name):
    _, tag, _ = spec(name)
    return root() / name / tag

def command(name):
    try:
        directory = target(name)
        _, _, asset = spec(name)
    except ValueError:
        return None
    if not asset.endswith('.zip'):
        path = directory / asset
        if path.is_file():
            return [str(path)]
    elif directory.is_dir():
        paths = [p for p in directory.rglob('*') if p.is_file() and p.name.lower()==name.lower()+'.exe']
        if len(paths) == 1 and paths[0].is_file():
            return [str(paths[0])]
    return None

def select_asset(release, asset, repository=None, tag=None):
    matches = [a for a in release.get('assets', []) if a.get('name') == asset]
    if len(matches) != 1:
        raise ValueError('Arquivo oficial não encontrado na versão selecionada.')
    a = matches[0]
    digest = a.get('digest') or ''
    url = a.get('browser_download_url') or ''
    parts = urlsplit(url)
    size = a.get('size')
    if (not re.fullmatch(r'sha256:[0-9a-fA-F]{64}', digest)
            or parts.scheme != 'https' or parts.netloc.lower() != 'github.com'
            or '/releases/download/' not in parts.path
            or not parts.path.endswith('/' + asset)
            or type(size) is not int or not 0 < size <= LIMIT):
        raise ValueError('Metadados ou SHA-256 do arquivo oficial inválidos.')
    if repository and parts.path != f'/{repository}/releases/download/{tag}/{asset}':
        raise ValueError('Origem do arquivo oficial divergente.')
    return url, digest[7:].lower(), size

def extract_zip(archive, directory):
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) > 10000 or sum(x.file_size for x in entries) > LIMIT:
            raise ValueError('Arquivo compactado excede limite.')
        seen = set()
        for entry in entries:
            path = PurePosixPath(entry.filename)
            if (path.is_absolute() or not path.parts or '..' in path.parts
                    or '\\' in entry.filename or any(':' in x for x in path.parts)
                    or stat.S_ISLNK(entry.external_attr >> 16)
                    or str(path).casefold() in seen):
                raise ValueError('Caminho inseguro ou duplicado no ZIP.')
            seen.add(str(path).casefold())
            out = directory.joinpath(*path.parts)
            if not out.resolve().is_relative_to(directory.resolve()):
                raise ValueError('Caminho fora do destino.')
            if entry.is_dir():
                out.mkdir(parents=True, exist_ok=True)
            else:
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(entry) as source, out.open('xb') as dest:
                    shutil.copyfileobj(source, dest)

SYSTEM_CA_FILES = (
    '/etc/ssl/certs/ca-certificates.crt',
    '/etc/ssl/cert.pem',
    '/etc/pki/tls/certs/ca-bundle.crt',
    '/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem',
)

def download_context():
    """Keep hostname and CA verification, independent of build-machine paths."""
    context = ssl.create_default_context()
    if sys.platform.startswith('linux'):
        override = os.environ.get('SSL_CERT_FILE')
        paths = (override,) if override else SYSTEM_CA_FILES
        for path in paths:
            if Path(path).is_file():
                context.load_verify_locations(cafile=path)
                break
        else:
            if override:
                raise ValueError('SSL_CERT_FILE aponta para um arquivo inexistente.')
    return context

def install(name):
    if command(name):
        return 'Componente já preparado.'
    repository, tag, asset = spec(name)
    destination = target(name)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise ValueError('Pasta de componente incompleta; remova-a manualmente e tente novamente.')
    url, expected, size = pinned_asset(repository, tag, asset)
    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        tmp = Path(tmp)
        download = tmp / 'download'
        digest, total = hashlib.sha256(), 0
        with urlopen(Request(url, headers={'User-Agent':'Doencaplay'}), timeout=30, context=download_context()) as response, download.open('wb') as out:
            while True:
                chunk = response.read(1024*1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > size:
                    raise ValueError('Download maior que o esperado.')
                digest.update(chunk)
                out.write(chunk)
        if total != size or digest.hexdigest() != expected:
            raise ValueError('Falha na verificação SHA-256; download descartado.')
        stage = tmp / 'ready'
        stage.mkdir()
        if asset.endswith('.zip'):
            extract_zip(download, stage)
            if len([p for p in stage.rglob('*') if p.is_file() and p.name.lower()==name.lower()+'.exe']) != 1:
                raise ValueError('Executável esperado não encontrado no ZIP.')
        else:
            path = stage / asset
            download.rename(path)
            path.chmod(0o700)
        (stage / 'upstream.json').write_text(json.dumps({'repository':repository,'tag':tag,'asset':asset,'sha256':expected},indent=2),encoding='utf-8')
        stage.rename(destination)
    return 'Componente preparado. Clique em Hospedar ou Conectar para abrir.'
