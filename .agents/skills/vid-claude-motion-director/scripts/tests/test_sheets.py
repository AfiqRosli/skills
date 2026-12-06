"""Tests for review/sheets.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import sheets  # noqa: E402

class TestSheets(unittest.TestCase):
    def test_tile_rows_rounds_up(self):
        self.assertEqual(sheets.tile_rows(13, 6), 3)
        self.assertEqual(sheets.tile_rows(12, 6), 2)
        self.assertEqual(sheets.tile_rows(0, 6), 1)


if __name__ == "__main__":
    unittest.main()
