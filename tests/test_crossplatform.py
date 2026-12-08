import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from doencaplay import components, hosting

class CrossPlatform(unittest.TestCase):
    def test_all_four_roles_have_pinned_components(self):
        for platform in ('linux','win32'):
            for name in ('sunshine','moonlight'):
                spec=components.SPECS[(platform,name)]
                self.assertEqual(len(components.pinned_asset(*spec)[1]),64)
    def test_windows_video_modes(self):
        with patch.object(hosting.sys,'platform','win32'):
            self.assertIn('windows-software',hosting.available_video_modes())
            self.assertNotIn('kwin-software',hosting.available_video_modes())
            self.assertEqual(hosting.recommended_video_mode(),'automatic')
        with tempfile.TemporaryDirectory() as tmp:
            cfg=hosting.profile(tmp,video_mode='windows-software').read_text()
            self.assertIn('capture = ddx',cfg)
            self.assertIn('encoder = software',cfg)
            self.assertIn('mouse = disabled',cfg)
