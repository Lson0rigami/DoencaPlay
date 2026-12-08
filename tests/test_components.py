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
