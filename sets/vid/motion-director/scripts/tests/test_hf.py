"""Tests for hf.py shared plumbing — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import hf  # noqa: E402

class TestHf(unittest.TestCase):
    def test_hf_cmd_pins_version(self):
        cmd = hf.hf_cmd("check")
        self.assertIn(f"hyperframes@{hf.HF_VERSION}", cmd)
        self.assertEqual(cmd[-1], "check")

    def test_sibling_runs_through_uv(self):
        cmd = hf.sibling("audio/mix.py", "--solo", "hook")
        self.assertEqual(cmd[:2], ["uv", "run"])
        self.assertIn("mix.py", str(cmd[2]))
        self.assertEqual(cmd[-2:], ["--solo", "hook"])

    def test_project_and_cues_read(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("project.json").write_text(json.dumps({"formats": ["vertical"], "duration": 10}), encoding="utf-8")
                self.assertEqual(hf.project()["formats"], ["vertical"])
                self.assertFalse(hf.has_music())
                self.assertFalse(hf.has_cues())
                Path("docs").mkdir()
                Path("docs/cues.json").write_text('[{"scene": "a", "beat": 1, "sound": "x"}]', encoding="utf-8")
                self.assertTrue(hf.has_cues())
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
