"""Tests for setup.py — run: uv run --with pyyaml -m unittest discover -s scripts/tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT = Path(__file__).parent.parent / "setup.py"
ASSETS = Path(__file__).parent.parent.parent / "assets"


def run_setup(root: Path, *extra):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--project-root", str(root),
         "--assets-dir", str(ASSETS), *extra],
        capture_output=True, text=True,
    )
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestSetup(unittest.TestCase):
    def test_blocked_without_cdo_core(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_setup(Path(tmp))
            self.assertEqual(proc.returncode, 1)

    def test_installs_and_finds_ux_delegates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            # fake synced UX delegates
            for skill in ("bmad-ux", "wondelai-ux-heuristics",
                          "emilkowalski-review-animations"):
                d = root / ".agents" / "skills" / skill
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text("x")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(data["design_ready"])
            self.assertIn("wondelai-ux-heuristics",
                          data["delegates"]["available"])
            self.assertIn("emilkowalski-review-animations",
                          data["delegates"]["available"])
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            dept = caps["departments"]["cdo-ux"]
            for cap in ("audit", "design", "research", "co-sign",
                        "produce", "consult"):
                self.assertIn(cap, dept["capabilities"])

    def test_seeds_backlog_and_maps_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            cfg_dir = root / "_bmad"
            cfg_dir.mkdir()
            (cfg_dir / "config.yaml").write_text("cdo: {}\n", encoding="utf-8")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((orch / "backlogs" / "ux.md").is_file())
            cfg = yaml.safe_load((cfg_dir / "config.yaml").read_text(encoding="utf-8"))
            self.assertEqual(cfg["cdo"]["backlog_map"]["ux"], "backlogs/ux.md")

    def test_idempotent_and_preserves_siblings(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            run_setup(root)
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            caps["departments"]["cdo-product"] = {"dept": "cdo-product"}
            (orch / "capabilities.yaml").write_text(yaml.safe_dump(caps), encoding="utf-8")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0)
            self.assertIn("backlogs/ux.md", data["skipped_existing"])
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            self.assertIn("cdo-product", caps["departments"])


if __name__ == "__main__":
    unittest.main()
