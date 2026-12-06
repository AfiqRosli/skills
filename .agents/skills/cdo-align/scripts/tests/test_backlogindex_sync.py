import hashlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CANONICAL = ROOT / "cdo-align" / "scripts" / "backlogindex.py"
VENDORED = [ROOT / skill / "scripts" / "backlogindex.py" for skill in (
    "cdo-batch", "cdo-continuity", "cdo-delivery", "cdo-review", "cdo-setup", "cdo-ux")]


class TestBacklogIndexSync(unittest.TestCase):
    def test_vendored_copies_are_byte_identical(self):
        expected = hashlib.sha256(CANONICAL.read_bytes()).hexdigest()
        mismatched = [str(path) for path in VENDORED
                      if hashlib.sha256(path.read_bytes()).hexdigest() != expected]
        self.assertEqual([], mismatched)


if __name__ == "__main__":
    unittest.main()
