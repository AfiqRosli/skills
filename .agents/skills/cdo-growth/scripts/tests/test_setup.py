"""Tests for setup.py — run: uv run -m unittest discover -s tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT = Path(__file__).parent.parent / "setup.py"
ASSETS = Path(__file__).parent.parent.parent / "assets"


def run(root):
    proc = subprocess.run([sys.executable, str(SCRIPT), "--project-root", str(root),
                           "--assets-dir", str(ASSETS)],
                          capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestSetup(unittest.TestCase):
    def test_installs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            proc, data = run(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((orch / "backlogs" / "content.md").is_file())
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            self.assertIn("feed", caps["departments"]["cdo-growth"]["capabilities"])

    def test_seeds_video_domain(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "orchestration").mkdir(parents=True)
            proc, data = run(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("video/README.md", data["seeded"])
            self.assertIn("video/INDEX.md", data["seeded"])
            video = root / "_bmad-output" / "video"
            self.assertTrue((video / "README.md").is_file())
            self.assertTrue((video / "INDEX.md").is_file())
            caps = yaml.safe_load(
                (root / "docs" / "orchestration" / "capabilities.yaml")
                .read_text(encoding="utf-8"))
            self.assertNotIn("requires",
                          caps["departments"]["cdo-growth"])

    def test_pull_framework_is_manifest_registered_delegate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "orchestration").mkdir(parents=True)
            skill = root / ".agents" / "skills" / "pull-framework"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("---\nname: pull-framework\n---\n", encoding="utf-8")
            proc, data = run(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            caps = yaml.safe_load(
                (root / "docs" / "orchestration" / "capabilities.yaml")
                .read_text(encoding="utf-8"))
            growth = caps["departments"]["cdo-growth"]
            produce = growth["capabilities"]["produce"]["delegates-when-installed"]
            consult = growth["capabilities"]["consult"]["delegates-when-installed"]
            self.assertIn("pull-framework", produce)
            self.assertIn("pull-framework", consult)
            self.assertIn("pull-framework", growth["delegates_probe"]["available"])
            self.assertNotIn("pull-framework", growth["delegates_probe"]["missing"])
            self.assertFalse(any(d.startswith("wdl-") for d in produce + consult))


if __name__ == "__main__":
    unittest.main()
