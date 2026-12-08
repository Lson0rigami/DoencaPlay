import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from doencaplay import hosting

class VideoModes(unittest.TestCase):
    def test_compatibility_replaces_duplicate_and_unsafe_automatic_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'sunshine.conf'
            path.write_text('encoder = vulkan\n encoder=vaapi\ncapture = portal\nav1_mode=3\ncustom=keep\n')
            hosting.profile(tmp,video_mode='kwin-software')
            rows=path.read_text().splitlines()
            self.assertEqual([r for r in rows if r.split('=')[0].strip()=='encoder'],['encoder = software'])
            self.assertIn('capture = kwin',rows)
            self.assertIn('av1_mode = 1',rows)
            self.assertIn('hevc_mode = 1',rows)
            self.assertIn('custom=keep',rows)
            self.assertIn('wan_encryption_mode = 2',rows)
            hosting.profile(tmp,video_mode='automatic')
            self.assertNotIn('encoder = software',path.read_text())
            self.assertNotIn('capture = kwin',path.read_text())
    def test_kde_uses_compatibility(self):
        with patch.object(hosting.sys,'platform','linux'), patch.dict(os.environ,{'WAYLAND_DISPLAY':'wayland-1','XDG_CURRENT_DESKTOP':'KDE'},clear=True):
            self.assertEqual(hosting.recommended_video_mode(),'kwin-software')
    def test_preserve_existing_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'sunshine.conf'
            path.write_text('encoder = vaapi\n')
            hosting.profile(tmp)
            self.assertIn('encoder = vaapi',path.read_text())
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            hosting.profile(video_mode='bad')
