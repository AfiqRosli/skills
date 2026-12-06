"""Tests for dispatch-order.py — frozen explicit dispatch authorization."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "dispatch-order.py"
READY = Path(__file__).parent.parent / "ready-set.py"


def make_orch(root: Path, confirmed=("S1",), backlog_text=""):
    orch = root / "docs" / "orchestration"
    (orch / "alignment" / "2026" / "10" / "14").mkdir(parents=True)
    (orch / "backlogs").mkdir(parents=True)
    (orch / "flow-ledger.yaml").write_text(
        "batch: {id: b1}\n"
        "pool:\n  confirmed: [%s]\n  quarantined: []\nstories: {}\n"
        % ", ".join(confirmed),
        encoding="utf-8")
    (orch / "backlogs" / "code.md").write_text(backlog_text, encoding="utf-8")
    for k in confirmed:
        (orch / "alignment" / "2026" / "10" / "14" / f"{k}.md").write_text(
            f"# Card {k}\n- **Confidence:** 90%\n\n## Externals Needed\n\n- none\n",
            encoding="utf-8")
    return orch


def run_order(orch: Path, root: Path, *args):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--orchestration-dir", str(orch),
         "--project-root", str(root), *args], capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestDispatchOrder(unittest.TestCase):
    def test_creates_fixed_auditable_order_in_ready_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S2", "S1"), backlog_text=(
                "- [x] S1 — first\n"
                "- [x] S2 — second | deps: S1\n"))
            proc, data = run_order(
                orch, root, "--instruction", "dispatch S1 and S2",
                "--keys", "S2,S1")
            self.assertEqual(proc.returncode, 0, data)
            self.assertEqual(data["status"], "created")
            self.assertEqual(data["order"]["keys"], ["S1", "S2"])
            text = Path(data["order"]["path"]).read_text(encoding="utf-8")
            self.assertIn("instruction: dispatch S1 and S2", text)
            self.assertIn("fixed: true", text)
            self.assertIn("status: pending", text)

    def test_refuses_when_selected_key_is_waiting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S2",), backlog_text=(
                "- [x] S2 — second | deps: S1\n"))
            proc, data = run_order(
                orch, root, "--instruction", "dispatch S2", "--keys", "S2")
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["status"], "refused")
            self.assertIn("S2", data["waiting"])

    def test_all_confirmed_freezes_current_pool_selection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S1",), backlog_text="- [x] S1 — first\n")
            proc, data = run_order(
                orch, root, "--instruction", "dispatch all confirmed",
                "--all-confirmed")
            self.assertEqual(proc.returncode, 0, data)
            self.assertEqual(data["order"]["keys"], ["S1"])
            text = Path(data["order"]["path"]).read_text(encoding="utf-8")
            self.assertIn("kind: all-confirmed", text)

    def test_complete_marks_order_consumed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S1",), backlog_text="- [x] S1 — first" + chr(10))
            _, data = run_order(
                orch, root, "--instruction", "dispatch S1", "--keys", "S1")
            path = data["order"]["path"]
            proc, refused = run_order(orch, root, "--complete", path)
            self.assertEqual(proc.returncode, 1, refused)
            self.assertIn("terminal ledger state", refused["errors"][0])
            ledger = orch / "flow-ledger.yaml"
            ledger.write_text(ledger.read_text(encoding="utf-8").replace(
                "stories: {}", "stories:" + chr(10) + "  S1:" + chr(10) + "    status: shipped"), encoding="utf-8")
            proc, done = run_order(orch, root, "--complete", path)
            self.assertEqual(proc.returncode, 0, done)
            self.assertEqual(done["status"], "completed")
            text = Path(path).read_text(encoding="utf-8")
            self.assertIn("status: completed", text)

    def test_all_confirmed_filters_select_foldered_video_program_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S1", "UX365-IGR-W01"), backlog_text=(
                "- [x] S1 — code item\n"))
            nested = orch / "backlogs" / "ux" / "365-daily-content"
            nested.mkdir(parents=True)
            (nested / "365-ig-reels.md").write_text(
                "---\ntheme: 365-daily-content\nepic: instagram-reels\n"
                "platform: instagram\nformat: reels\n---\n"
                "- [x] UX365-IGR-W01 — week batch | kind: video-batch\n",
                encoding="utf-8")
            proc, data = run_order(
                orch, root, "--instruction", "dispatch all confirmed ux reels",
                "--all-confirmed", "--filter", "backlog=ux",
                "--filter", "platform=instagram", "--filter", "kind=video-batch")
            self.assertEqual(proc.returncode, 0, data)
            self.assertEqual(data["order"]["keys"], ["UX365-IGR-W01"])
            text = Path(data["order"]["path"]).read_text(encoding="utf-8")
            self.assertIn("platform: instagram", text)
            self.assertIn("kind: video-batch", text)

    def test_explicit_key_must_match_filters(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orch = make_orch(root, confirmed=("S1",), backlog_text="- [x] S1 — code item\n")
            proc, data = run_order(
                orch, root, "--instruction", "dispatch S1", "--keys", "S1",
                "--filter", "platform=instagram")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("do not match", data["errors"][0])


if __name__ == "__main__":
    unittest.main()
