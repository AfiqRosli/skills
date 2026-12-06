"""Tests for new_project.py generated content — unittest discoverable. Stdlib only; no ffmpeg/npx needed."""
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

import new_project  # noqa: E402


class TestNewProjectContent(unittest.TestCase):
    def test_claude_section_renders_and_uses_python_invocations(self):
        rendered = new_project.CLAUDE_SECTION.format(skill_dir="/x")
        self.assertIn("clip.py", rendered)
        self.assertIn("render_all.py", rendered)
        self.assertNotIn(".sh", rendered)
        self.assertIn("layout.js", rendered)

    def test_fonts_css_teaches_root_relative_paths(self):
        self.assertIn("assets/fonts/", new_project.FONTS_CSS)

    def test_project_scaffold_creates_memlog(self):
        source = (SCRIPTS / "new_project.py").read_text(encoding="utf-8")
        self.assertIn('Path(".memlog.md").write_text', source)
        self.assertIn("Record headless assumptions", source)


if __name__ == "__main__":
    unittest.main()
