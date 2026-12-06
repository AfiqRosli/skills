import unittest
from pathlib import Path


class TestWatchPool(unittest.TestCase):
    def test_pep723_declares_yaml_import(self):
        text = Path(__file__).parents[1].joinpath("watch-pool.py").read_text(encoding="utf-8")
        self.assertRegex(text, r'dependencies = \["pyyaml(?:>=[^"\]]+)?"\]')
        self.assertIn("import yaml", text)


if __name__ == "__main__":
    unittest.main()
