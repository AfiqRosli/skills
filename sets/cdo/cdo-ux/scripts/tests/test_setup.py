"""Tests for setup.py — run: uv run --with pyyaml -m unittest discover -s scripts/tests"""
import json
import shutil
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
                          "emilkowalski-review-animations",
                          "motion-director"):
                d = root / ".agents" / "skills" / skill
                d.mkdir(parents=True)
                (d / "SKILL.md").write_text("x")
            md = root / ".agents" / "skills" / "motion-director"
            (md / "CHANGELOG.md").write_text("## 1.1.0-house" + chr(10), encoding="utf-8")
            (md / "references").mkdir()
            (md / "references" / "layout.md").write_text("layout", encoding="utf-8")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue(data["design_ready"])
            self.assertIn("wondelai-ux-heuristics",
                          data["delegates"]["available"])
            self.assertIn("emilkowalski-review-animations",
                          data["delegates"]["available"])
            self.assertIn("motion-director",
                          data["delegates"]["available"])
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            dept = caps["departments"]["cdo-ux"]
            for cap in ("audit", "design", "video", "research", "co-sign",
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
            self.assertTrue((orch / "backlogs" / "ux" / "365-daily-content" /
                             "365-ig-reels.md").is_file())
            self.assertTrue((orch / "backlogs" / "ux" / "meme-content" /
                             "meme-ig-feed.md").is_file())
            cfg = yaml.safe_load((cfg_dir / "config.yaml").read_text(encoding="utf-8"))
            self.assertEqual(cfg["cdo"]["backlog_map"]["ux"], "backlogs/ux.md")
            self.assertEqual(cfg["cdo"]["backlog_map"]["ux-programs"],
                             "backlogs/ux")

    def test_updates_stale_help_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            cfg_dir = root / "_bmad"
            cfg_dir.mkdir()
            help_csv = cfg_dir / "module-help.csv"
            help_csv.write_text(
                "cdo-ux,cdo-ux,UX & Experience Design,UX,old,workflow,"
                "audit|design|research|co-sign|setup,dispatch,cdo-batch,,false,"
                "docs/orchestration/capabilities.yaml,old\n",
                encoding="utf-8")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            row = help_csv.read_text(encoding="utf-8")
            self.assertIn("audit|design|video|research|co-sign|setup", row)
            self.assertIn("direction memory", row)

    def test_policy_map_is_written_with_project_resolution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = root / "docs" / "orchestration"
            orch.mkdir(parents=True)
            local_assets = root / "installed-cdo-ux" / "assets"
            shutil.copytree(ASSETS, local_assets)
            proc, data = run_setup(root, "--assets-dir", str(local_assets))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            caps = yaml.safe_load((orch / "capabilities.yaml").read_text(encoding="utf-8"))
            policy = caps["departments"]["cdo-ux"]["capabilities"]["video"]["policy-map"]
            self.assertEqual(policy, "{project-root}/installed-cdo-ux/assets/direction-map.yaml")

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

    def test_foreign_motion_director_is_not_accepted_as_house_delegate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "orchestration").mkdir(parents=True)
            md = root / ".agents" / "skills" / "motion-director"
            md.mkdir(parents=True)
            (md / "SKILL.md").write_text("upstream-looking copy", encoding="utf-8")
            proc, data = run_setup(root)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("motion-director", data["delegates"]["missing"])
            self.assertNotIn("motion-director", data["delegates"]["available"])


if __name__ == "__main__":
    unittest.main()
