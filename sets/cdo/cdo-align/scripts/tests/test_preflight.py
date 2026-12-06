"""Tests for preflight.py — run: uv run -m unittest discover -s tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "preflight.py"

CHECKLIST = "# Alignment Checklist\n\n## Needs Attention\n\n## Routine Review\n"

DOCTRINE = """# Doctrine

## Standing Policies

- P1: naming rule
- P2: dep rule

## Decision Log

- 2026-10-20 — newest decision
- 2026-10-19 — second newest
"""

CARD = """---
key: "S9"
declared_surface: ["env-changed"]
grounded_against:
  commit: "aaaa1111"
  drafted: "2026-10-20"
---

# Alignment Card — S9
"""


def run_preflight(orch: Path, extra=()):
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "--orchestration-dir", str(orch), *extra],
        capture_output=True, text=True,
    )
    return proc, json.loads(proc.stdout) if proc.stdout else None


def make_orch(root: Path) -> Path:
    orch = root / "docs" / "orchestration"
    (orch / "backlogs").mkdir(parents=True)
    (orch / "alignment" / "drafts").mkdir(parents=True)
    (orch / "alignment-checklist.md").write_text(CHECKLIST, encoding="utf-8")
    (orch / "doctrine.md").write_text(DOCTRINE, encoding="utf-8")
    (orch / "intent.md").write_text(
        "# Intent\nRefreshed: 2026-10-21\n\nThrust: ship the funnel.\n",
        encoding="utf-8")
    (orch / "backlogs" / "code.md").write_text(
        "- [ ] S1 — first\n- [A] S2 — aligned\n- [?] S3 — undraftable\n"
        "- [ ] S4 — fourth\n",
        encoding="utf-8")
    return orch


class TestPreflight(unittest.TestCase):
    def test_worklist_selects_unaligned_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_preflight(make_orch(Path(tmp)))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([w["key"] for w in data["worklist"]],
                             ["S1", "S4"])
            skipped = {s["key"]: s["reason"] for s in data["skipped"]}
            self.assertEqual(skipped, {"S2": "draft filed",
                                       "S3": "undraftable"})

    def test_story_overrides_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_preflight(make_orch(Path(tmp)),
                                       ["--story", "S3"])
            self.assertEqual([w["key"] for w in data["worklist"]], ["S3"])

    def test_limit_caps(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_preflight(make_orch(Path(tmp)), ["--limit", "1"])
            self.assertEqual(len(data["worklist"]), 1)

    def test_doctrine_slice_and_intent_staleness(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_preflight(make_orch(Path(tmp)))
            self.assertIn("P1", data["doctrine"]["standing_policies"])
            self.assertEqual(data["doctrine"]["newest_log_date"],
                             "2026-10-20")
            # intent refreshed 10-21 >= newest log 10-20 → not stale
            self.assertFalse(data["intent"]["stale"])

    def test_stale_intent_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            (orch / "intent.md").write_text(
                "# Intent\nRefreshed: 2026-10-15\n", encoding="utf-8")
            proc, data = run_preflight(orch)
            self.assertTrue(data["intent"]["stale"])

    def test_corpus_index_reads_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            (orch / "alignment" / "drafts" / "S9.md").write_text(
                CARD, encoding="utf-8")
            proc, data = run_preflight(orch)
            d = data["corpus"]["drafts"][0]
            self.assertEqual(d["key"], "S9")
            self.assertEqual(d["declared_surface"], ["env-changed"])
            self.assertEqual(d["grounded_commit"], "aaaa1111")

    def test_backlog_map_selects_mapped_file(self):
        """--backlog-map carries the cdo:backlog_map config — a mapped
        backlog outside {orch}/backlogs is scanned, the default dir
        untouched by the map."""
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            (orch / "alt").mkdir()
            (orch / "alt" / "code.md").write_text(
                "- [ ] S9 — mapped\n", encoding="utf-8")
            proc, data = run_preflight(
                orch, ["--backlog-map", json.dumps({"code": "alt/code.md"})])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual([w["key"] for w in data["worklist"]], ["S9"])

    def test_backlog_map_malformed_is_named_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_preflight(
                make_orch(Path(tmp)), ["--backlog-map", "not json"])
            self.assertEqual(proc.returncode, 2)
            self.assertTrue(any("backlog-map" in e for e in data["errors"]))

    def test_missing_stores_warn_not_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = Path(tmp) / "docs" / "orchestration"
            (orch / "backlogs").mkdir(parents=True)
            proc, data = run_preflight(orch)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertFalse(data["scaffold"]["checklist"])
            self.assertTrue(data["warnings"])

    def test_foldered_theme_epic_backlog_scans_with_hierarchy(self):
        """backlogs/ux/{theme}/{epic}.md is first-class; hierarchy rides as
        metadata while keys stay flat."""
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            theme = orch / "backlogs" / "ux" / "365-daily-content"
            theme.mkdir(parents=True)
            (theme / "365-ig-reels.md").write_text(
                "---\n"
                "theme: 365-daily-content\n"
                "epic: instagram-reels\n"
                "platform: instagram\n"
                "---\n\n"
                "- [ ] UX365-IGR-W01 — Produce week 1 reels batch, 7 daily shorts | kind: video-batch | format: reels\n",
                encoding="utf-8")
            proc, data = run_preflight(orch, ["--all"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            row = next(w for w in data["worklist"] if w["key"] == "UX365-IGR-W01")
            self.assertEqual(row["theme"], "365-daily-content")
            self.assertEqual(row["epic"], "instagram-reels")
            self.assertEqual(row["platform"], "instagram")
            self.assertEqual(row["kind"], "video-batch")
            self.assertEqual(row["backlog_id"],
                             "ux/365-daily-content/365-ig-reels")

    def test_backlog_map_directory_scans_nested_once(self):
        """A directory backlog_map value is recursive and does not duplicate
        entries through its nested-id and stem aliases."""
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            theme = orch / "backlogs" / "ux" / "365-daily-content"
            theme.mkdir(parents=True)
            (theme / "365-ig-reels.md").write_text(
                "- [ ] UX365-IGR-W01 — week batch | kind: video-batch\n",
                encoding="utf-8")
            proc, data = run_preflight(
                orch, ["--all", "--backlog-map",
                       json.dumps({"ux-programs": "backlogs/ux"})])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            keys = [w["key"] for w in data["worklist"]]
            self.assertEqual(keys.count("UX365-IGR-W01"), 1)

    def test_html_commented_backlog_examples_are_inert(self):
        with tempfile.TemporaryDirectory() as tmp:
            orch = make_orch(Path(tmp))
            (orch / "backlogs" / "ux.md").write_text(
                "<!-- Example — uncomment and edit when ready:\n"
                "- [ ] UX365-SYS-001 — example system story\n"
                "-->\n",
                encoding="utf-8")
            proc, data = run_preflight(orch, ["--all"])
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertNotIn("UX365-SYS-001",
                             [w["key"] for w in data["worklist"]])


if __name__ == "__main__":
    unittest.main()
