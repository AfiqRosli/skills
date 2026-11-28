"""Tests for calendar.py + video-export.py — run: uv run -m unittest discover -s tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).parent.parent


def run(script, *args):
    proc = subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                          capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestCalendar(unittest.TestCase):
    def _orch(self, root, lines):
        d = root / "orch" / "content"
        d.mkdir(parents=True)
        (d / "calendar.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        return str(root / "orch")

    def test_counts_and_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = self._orch(Path(tmp), [
                "# Editorial calendar",
                "",
                "- 2026-11-28 → CT5 → launch post → queued",
                "- 2026-11-20 → CT2 → guide → published",
                "- 2026-11-10 → CT1 → draft → drafted",
            ])
            proc, data = run("calendar.py", "--orchestration-dir", orch)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["counts"], {"queued": 1, "published": 1, "drafted": 1})
            self.assertEqual(data["next"], "CT5")

    def test_missing_file_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = Path(tmp) / "orch"
            orch.mkdir(parents=True)
            proc, data = run("calendar.py", "--orchestration-dir", str(orch))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["queued"], 0)
            self.assertIsNone(data["next"])


class TestVideoExport(unittest.TestCase):
    def _video(self, root, slug="my-cut"):
        out = root / "video" / "projects" / slug / "out"
        out.mkdir(parents=True)
        (out / f"{slug}.final.mp4").write_bytes(b"\x00" * 8)
        (out / "poster.png").write_bytes(b"\x89PNG")
        (out / "first.png").write_bytes(b"\x89PNG")
        (root / "video" / "INDEX.md").write_text(
            "# Video register\n\n"
            "| Slug | Channel (platform/format) | Date | Version | Path |\n"
            "|---|---|---|---|---|\n", encoding="utf-8")
        return root / "video"

    def test_exports_slot_and_registers(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = self._video(Path(tmp))
            proc, data = run(
                "video-export.py", "--video-dir", str(video),
                "--project", "my-cut", "--platform", "instagram",
                "--format", "reels", "--version", "v3")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["status"], "exported")
            slot = Path(data["slot"])
            self.assertTrue((slot / "my-cut.mp4").is_file())
            self.assertTrue((slot / "poster.png").is_file())
            self.assertTrue((slot / "first.png").is_file())
            idx = (video / "INDEX.md").read_text(encoding="utf-8")
            self.assertIn("| my-cut | instagram/reels |", idx)
            self.assertIn("| v3 |", idx)

    def test_reexport_bumps_version_not_duplicates(self):
        with tempfile.TemporaryDirectory() as tmp:
            video = self._video(Path(tmp))
            for v in ("v1", "v2"):
                run("video-export.py", "--video-dir", str(video),
                    "--project", "my-cut", "--platform", "instagram",
                    "--format", "reels", "--version", v)
            idx_rows = [l for l in (video / "INDEX.md")
                        .read_text(encoding="utf-8").splitlines()
                        if l.startswith("| my-cut")]
            self.assertEqual(len(idx_rows), 1)
            self.assertIn("| v2 |", idx_rows[0])

    def test_no_final_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "video" / "projects" / "my-cut" / "out"
            out.mkdir(parents=True)
            proc, data = run("video-export.py", "--video-dir",
                             str(Path(tmp) / "video"), "--project", "my-cut",
                             "--platform", "instagram", "--format", "reels")
            self.assertEqual(proc.returncode, 2)
            self.assertIn("errors", data)


if __name__ == "__main__":
    unittest.main()
