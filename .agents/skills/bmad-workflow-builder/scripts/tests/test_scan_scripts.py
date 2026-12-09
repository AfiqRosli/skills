"""Tests for scan-scripts.py."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "scan-scripts.py"


def run_scan(skill: Path):
    proc = subprocess.run([sys.executable, str(SCRIPT), str(skill)],
                          capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestScanScripts(unittest.TestCase):
    def test_hyphenated_script_accepts_underscore_test_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill = Path(tmp)
            tests = skill / "scripts" / "tests"
            tests.mkdir(parents=True)
            (skill / "scripts" / "validate-pull.py").write_text(
                "#!/usr/bin/env python3\n# /// script\n# requires-python = '>=3.10'\n# ///\n",
                encoding="utf-8")
            (tests / "test_validate_pull.py").write_text(
                "import unittest\n", encoding="utf-8")

            proc, data = run_scan(skill)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            missing = data["assessments"]["script_summary"]["missing_tests"]
            self.assertNotIn("validate-pull.py", missing)


if __name__ == "__main__":
    unittest.main()
