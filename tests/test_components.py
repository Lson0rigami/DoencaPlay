import tempfile
import unittest
from pathlib import Path
import zipfile
from doencaplay import components

class ComponentTests(unittest.TestCase):
    def test_asset_digest_required(self):
        asset = 'test.zip'
        row = {'name':asset,'browser_download_url':'https://github.com/example/project/releases/download/v1/test.zip','size':10}
        with self.assertRaises(ValueError):
            components.select_asset({'assets':[row]},asset)
        row['digest']='sha256:'+'a'*64
        self.assertEqual(components.select_asset({'assets':[row]},asset)[1],'a'*64)
    def test_zip_rejects_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root / 'bad.zip'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('../escape.txt','unsafe')
            out = root/'out'
            out.mkdir()
            with self.assertRaises(ValueError):
                components.extract_zip(archive,out)
            self.assertFalse((root/'escape.txt').exists())
    def test_zip_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            archive = root/'good.zip'
            with zipfile.ZipFile(archive,'w') as z:
                z.writestr('Moonlight.exe','fixture')
            out = root/'out'
            out.mkdir()
            components.extract_zip(archive,out)
            self.assertEqual((out/'Moonlight.exe').read_text(),'fixture')

    def test_pins_cover_all_components(self):
        for repository,tag,asset in components.SPECS.values():
            url,digest,size=components.pinned_asset(repository,tag,asset)
            self.assertIn('/releases/download/',url)
            self.assertNotIn('api.github.com',url)
            self.assertEqual(len(digest),64)
            self.assertGreater(size,0)

    def test_install_without_api_and_reject_tampering(self):
        import hashlib
        import io
        from unittest.mock import patch
        payload=b'fake AppImage fixture'
        spec=('example/project','v1','test.AppImage')
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(components,'root',return_value=Path(tmp)), patch.object(components,'spec',return_value=spec), patch.dict(components.PINS,{spec:(hashlib.sha256(payload).hexdigest(),len(payload))}):
                with patch.object(components,'urlopen',return_value=io.BytesIO(b'x'*len(payload))):
                    with self.assertRaises(ValueError):
                        components.install('sunshine')
                self.assertFalse(components.target('sunshine').exists())
                with patch.object(components,'urlopen',return_value=io.BytesIO(payload)) as download:
                    components.install('sunshine')
                    download.assert_called_once()
                    self.assertEqual(download.call_args.args[0].full_url,'https://github.com/example/project/releases/download/v1/test.AppImage')
                self.assertEqual(Path(components.command('sunshine')[0]).read_bytes(),payload)

    def test_download_context_keeps_tls_validation(self):
        import ssl
        context=components.download_context()
        self.assertEqual(context.verify_mode,ssl.CERT_REQUIRED)
        self.assertTrue(context.check_hostname)

    def test_linux_loads_system_ca_explicitly(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            cafile=Path(tmp)/'ca.pem'
            cafile.write_text('fixture')
            with patch.object(components.sys,'platform','linux'), patch.dict(components.os.environ,{},clear=True), patch.object(components,'SYSTEM_CA_FILES',(str(cafile),)), patch.object(components.ssl,'create_default_context') as factory:
                self.assertIs(components.download_context(),factory.return_value)
                factory.return_value.load_verify_locations.assert_called_once_with(cafile=str(cafile))
