"""Tests for audio/mux.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import mux  # noqa: E402

class TestMux(unittest.TestCase):
    def test_final_name(self):
        self.assertEqual(mux.final_name("out/vertical.mp4"), "out/vertical.final.mp4")

    def test_final_name_preserves_suffix(self):
        self.assertEqual(mux.final_name("out/wide.mp4"), "out/wide.final.mp4")


if __name__ == "__main__":
    unittest.main()
