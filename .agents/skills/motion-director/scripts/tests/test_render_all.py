"""Tests for render_all.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import render_all  # noqa: E402

class TestRenderAll(unittest.TestCase):
    def test_every_format_rendered_then_primary_restored(self):
        calls = []
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("project.json").write_text(json.dumps({"formats": ["vertical", "wide"], "duration": 5}), encoding="utf-8")
                Path("out").mkdir()
                with mock.patch.object(render_all, "run"), mock.patch.object(render_all, "shells") as sh:
                    sh.side_effect = lambda *a: calls.append(a)
                    render_all.render_formats(["vertical", "wide"], "draft")
            finally:
                os.chdir(old)
        self.assertEqual(calls, [("vertical",), ("wide",)])

    def test_primary_restored_when_render_fails(self):
        calls = []
        with mock.patch.object(render_all, "run", side_effect=RuntimeError("boom")), \
             mock.patch.object(render_all, "shells") as sh:
            sh.side_effect = lambda *a: calls.append(a)
            with self.assertRaises(RuntimeError):
                render_all.render_and_restore(["vertical", "wide"], "draft")
        self.assertEqual(calls[0], ("vertical",))
        self.assertEqual(calls[-1], ("vertical",))
        self.assertNotIn(("wide",), calls[1:], "render exploded before wide was reached, or restore order wrong")

    def test_verify_failure_is_not_swallowed(self):
        source = (SCRIPTS / "render_all.py").read_text(encoding="utf-8")
        verify_line = next(line for line in source.splitlines() if "audio/verify.py" in line)
        self.assertNotIn("check=False", verify_line)


if __name__ == "__main__":
    unittest.main()
