"""Tests for scan-path-standards.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scan-path-standards.py"


def run_scan(skill: Path):
    proc = subprocess.run([sys.executable, str(SCRIPT), str(skill)],
                          capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestScanPathStandards(unittest.TestCase):
    def test_analysis_artifacts_are_not_scanned_as_operative_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            (skill / "SKILL.md").write_text(
                "---\nname: fixture\ndescription: fixture\n---\n",
                encoding="utf-8")
            report_dir = skill / ".analysis" / "old-run"
            report_dir.mkdir(parents=True)
            (report_dir / "skill-analysis-report.md").write_text(
                "Historical quote: `./references/old.md` was wrong.\n",
                encoding="utf-8")

            proc, data = run_scan(skill)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["summary"]["total_findings"], 0)
            self.assertNotIn(str(Path(".analysis") / "old-run" / "skill-analysis-report.md"),
                             data["files_scanned"])

    def test_operative_files_are_still_scanned(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            (skill / "SKILL.md").write_text(
                "---\nname: fixture\ndescription: fixture\n---\n",
                encoding="utf-8")
            refs = skill / "references"
            refs.mkdir()
            (refs / "bad.md").write_text("Load ./references/other.md now.\n",
                                         encoding="utf-8")

            proc, data = run_scan(skill)
            self.assertEqual(proc.returncode, 1)
            self.assertGreater(data["summary"]["total_findings"], 0)

    def test_root_memlog_is_process_memory_not_prompt_content(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            (skill / "SKILL.md").write_text(
                "---\nname: fixture\ndescription: fixture\n---\n",
                encoding="utf-8")
            (skill / ".memlog.md").write_text(
                "---\ntopic: fixture\n---\n\n- (decision) fixture with ./references/process-note.md\n",
                encoding="utf-8")
            (skill / "NOTES.md").write_text("prompt content\n", encoding="utf-8")

            proc, data = run_scan(skill)
            self.assertEqual(proc.returncode, 1)
            files = {f["file"] for f in data["findings"]
                     if f["category"] == "structure"}
            self.assertNotIn(".memlog.md", files)
            self.assertIn("NOTES.md", files)
            self.assertNotIn(".memlog.md", data["files_scanned"])


if __name__ == "__main__":
    unittest.main()
