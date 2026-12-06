"""Tests for review/stills.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import stills  # noqa: E402

class TestStills(unittest.TestCase):
    def test_beats_map_to_seconds_on_the_grid(self):
        ts = stills.still_times([2, 8], bpm=120, offset=0, duration=30)
        self.assertEqual(ts, [1.0, 4.0])

    def test_offset_is_added(self):
        ts = stills.still_times([0], bpm=120, offset=1.5, duration=30)
        self.assertEqual(ts, [1.5])

    def test_default_four_evenly_spaced(self):
        ts = stills.still_times([], bpm=120, offset=0, duration=20)
        self.assertEqual(ts, [3.0, 8.0, 13.0, 18.0])

    def test_times_clamped_inside_duration(self):
        ts = stills.still_times([100], bpm=120, offset=0, duration=10)
        self.assertEqual(ts, [9.98])

    def test_tile_geometry(self):
        self.assertEqual(stills.tile_geometry(4), (4, 1))
        self.assertEqual(stills.tile_geometry(5), (4, 2))
        self.assertEqual(stills.tile_geometry(2), (2, 1))


if __name__ == "__main__":
    unittest.main()
