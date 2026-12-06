"""Tests for doctor.py — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import doctor  # noqa: E402

class TestDoctor(unittest.TestCase):
    def test_missing_project_reports_failures(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                rows = doctor.checks()
                by_label = {label: passed for label, passed, _ in rows}
                self.assertFalse(by_label["project.json"])
                self.assertFalse(by_label["GSAP served locally"])
                self.assertTrue(by_label["no CDN scripts"])
            finally:
                os.chdir(old)

    def test_cdn_detected_in_index(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            os.chdir(d)
            try:
                Path("index.html").write_text('<script src="https://cdn.jsdelivr.net/x.js">', encoding="utf-8")
                rows = doctor.checks()
                by_label = {label: passed for label, passed, _ in rows}
                self.assertFalse(by_label["no CDN scripts"])
            finally:
                os.chdir(old)


if __name__ == "__main__":
    unittest.main()
