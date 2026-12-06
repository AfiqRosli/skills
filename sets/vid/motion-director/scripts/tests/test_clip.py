"""Tests for clip.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import clip  # noqa: E402

class TestClipRestore(unittest.TestCase):
    def test_primary_format_restored_even_on_failure(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                with mock.patch.object(clip, "shells") as sh, \
                     mock.patch.object(clip, "run", side_effect=RuntimeError("render exploded")):
                    sh.side_effect = lambda *a: calls.append(a)
                    with self.assertRaises(RuntimeError):
                        clip.render_solo("hook", "draft", "vertical", "vertical")
            finally:
                os.chdir(old)
        self.assertEqual(calls[0], ("vertical", "--solo", "hook"))
        self.assertEqual(calls[-1], ("vertical",))

    def test_returns_sounded_false_without_music_or_cues(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("project.json").write_text(json.dumps({"formats": ["vertical"], "duration": 5}), encoding="utf-8")
                with mock.patch.object(clip, "shells"), mock.patch.object(clip, "run"):
                    self.assertFalse(clip.render_solo("hook", "draft", "vertical", "vertical"))
            finally:
                os.chdir(old)

    def test_verify_failure_is_not_swallowed(self):
        source = (SCRIPTS / "clip.py").read_text(encoding="utf-8")
        verify_line = next(line for line in source.splitlines() if "audio/verify.py" in line)
        self.assertNotIn("check=False", verify_line)


if __name__ == "__main__":
    unittest.main()
