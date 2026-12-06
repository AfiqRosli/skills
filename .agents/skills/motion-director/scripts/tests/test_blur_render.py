"""Tests for blur_render.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(SCRIPTS / "review"))
sys.path.insert(0, str(SCRIPTS / "audio"))

import blur_render  # noqa: E402

class TestBlurRender(unittest.TestCase):
    def test_fps_parsed_from_index_html(self):
        self.assertEqual(blur_render.project_fps('<html data-fps="60">'), 60)

    def test_fps_defaults_to_30(self):
        self.assertEqual(blur_render.project_fps("<html>"), 30)

    def test_subframe_limit_exits(self):
        with self.assertRaises(SystemExit):
            blur_render.check_subframes(60, 8)

    def test_subframe_limit_passes_at_boundary(self):
        self.assertEqual(blur_render.check_subframes(30, 8), 240)

    def test_crf_ladder(self):
        self.assertLess(blur_render.CRF["delivery"], blur_render.CRF["looks"])
        self.assertLess(blur_render.CRF["looks"], blur_render.CRF["draft"])


if __name__ == "__main__":
    unittest.main()
