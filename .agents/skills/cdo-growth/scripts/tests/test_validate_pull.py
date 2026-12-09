"""Tests for validate-pull.py — run: uv run -m unittest discover -s tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "validate-pull.py"


def run(orch):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--orchestration-dir", str(orch)],
        capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


def make_orch(root, lines):
    orch = root / "docs" / "orchestration"
    (orch / "backlogs").mkdir(parents=True)
    (orch / "backlogs" / "content.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8")
    return orch


class TestValidatePull(unittest.TestCase):
    def test_unaligned_unassessed_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [ ] CT1 — candidate | source: S1 | kind: post | pull: unassessed",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["status"], "pass")
            self.assertEqual(data["checked"], 1)

    def test_confirmed_unassessed_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [x] CT1 — confirmed | source: S1 | kind: post | pull: unassessed",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["findings"][0]["issue"], "unassessed-after-alignment")

    def test_alignment_filed_unassessed_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [A] CT1 — drafted | source: S1 | kind: post | pull: unassessed",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["findings"][0]["issue"], "unassessed-after-alignment")

    def test_confirmed_missing_pull_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [x] CT1 — legacy | source: S1 | kind: post",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["findings"][0]["issue"], "missing-pull-status")

    def test_unknown_status_fails_on_any_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [ ] CT1 — candidate | source: S1 | kind: post | pull: strong",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["findings"][0]["issue"], "unknown-pull-status")

    def test_key_filter_ignores_other_invalid_items(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [x] CT1 — bad legacy | source: S1 | kind: post | pull: unassessed",
                "- [x] CT2 — current | source: S2 | kind: post | pull: active-pull",
            ])
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--orchestration-dir", str(orch),
                 "--key", "CT2"], capture_output=True, text=True)
            data = json.loads(proc.stdout)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["checked"], 1)
            self.assertEqual(data["status"], "pass")

    def test_terminal_statuses_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp), [
                "- [A] CT1 — drafted | source: S1 | kind: post | pull: active-pull",
                "- [x] CT2 — confirmed | source: S2 | kind: post | pull: insufficient-evidence",
            ])
            proc, data = run(orch)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["status"], "pass")
            self.assertEqual(data["checked"], 2)


if __name__ == "__main__":
    unittest.main()
