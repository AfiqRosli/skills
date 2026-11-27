#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml"]
# ///
"""Tests for sync.py."""

from __future__ import annotations

import tempfile
import unittest
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

_script_path = Path(__file__).resolve().parent.parent / "sync.py"
_spec = spec_from_file_location("srm_sync", _script_path)
_mod = module_from_spec(_spec)
_spec.loader.exec_module(_mod)


class TestNaming(unittest.TestCase):
    def test_slug_basic(self):
        self.assertEqual(_mod.slug("Hello World"), "hello-world")

    def test_slug_underscores_and_case(self):
        self.assertEqual(_mod.slug("Foo_Bar BAZ"), "foo-bar-baz")

    def test_slug_strips_non_alnum(self):
        self.assertEqual(_mod.slug("--a--b--"), "a-b")
        self.assertEqual(_mod.slug("!!!"), "")

    def test_resolve_tokens(self):
        out = _mod.resolve("{skills_repo_root}/x/{project-root}", {
            "skills_repo_root": "/repos", "project-root": "/proj"})
        self.assertEqual(out, "/repos/x//proj")

    def test_registry_get_case_insensitive(self):
        data = {"repos": [{"name": "BMAD-CYBERSEC"}, {"name": "wondelai"}]}
        self.assertEqual(_mod.registry_get(data, "bmad-cybersec")["name"], "BMAD-CYBERSEC")
        self.assertIsNone(_mod.registry_get(data, "nope"))


class TestFrontmatter(unittest.TestCase):
    def test_parse_and_dump_roundtrip(self):
        text = "---\nname: foo\ndescription: bar\n---\n\n# Body\n"
        fm, body = _mod.parse_frontmatter(text)
        self.assertEqual(fm["name"], "foo")
        self.assertIn("# Body", body)
        out = _mod.dump_frontmatter(fm, body)
        fm2, body2 = _mod.parse_frontmatter(out)
        self.assertEqual(fm2, fm)
        self.assertIn("# Body", body2)

    def test_parse_no_frontmatter(self):
        fm, body = _mod.parse_frontmatter("# just md\n")
        self.assertEqual(fm, {})
        self.assertEqual(body, "# just md\n")

    def test_first_line_skips_headers_and_fm(self):
        self.assertEqual(_mod.first_line("---\nx: 1\n---\n\nReal title here\n"), "Real title here")
        self.assertEqual(_mod.first_line(""), "")


class TestDeref(unittest.TestCase):
    def test_deref_dir_passthrough(self):
        with tempfile.TemporaryDirectory() as td:
            d = Path(td) / "real"
            d.mkdir()
            self.assertEqual(_mod.deref(d, td), d)

    def test_deref_windows_symlink_file(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "target-dir").mkdir()
            link = root / ".agents" / "skills"
            link.mkdir(parents=True)
            f = link / "target-dir"
            f.write_text("../../target-dir", encoding="utf-8")
            self.assertEqual(_mod.deref(f, root), (root / "target-dir").resolve())

    def test_deref_real_file_untouched(self):
        with tempfile.TemporaryDirectory() as td:
            f = Path(td) / "README.md"
            f.write_text("# docs\n" * 100, encoding="utf-8")
            self.assertEqual(_mod.deref(f, td), f)


class TestOriginMarkers(unittest.TestCase):
    def test_write_read_origin_roundtrip(self):
        with tempfile.TemporaryDirectory() as td:
            _mod.write_origin(td, "repo-x", "src/core", "abc1234")
            m = _mod.read_origin(td)
            self.assertEqual(m["repo"], "repo-x")
            self.assertEqual(m["source"], "src/core")
            self.assertEqual(m["commit"], "abc1234")
            self.assertIn("synced_at", m)

    def test_read_origin_missing_and_corrupt(self):
        with tempfile.TemporaryDirectory() as td:
            self.assertIsNone(_mod.read_origin(td))
            (Path(td) / _mod.ORIGIN).write_text("{not json", encoding="utf-8")
            self.assertIsNone(_mod.read_origin(td))

    def test_origin_marker_name(self):
        self.assertEqual(_mod.ORIGIN, ".srm-origin")


class TestClaimable(unittest.TestCase):
    def test_claimable_states(self):
        with tempfile.TemporaryDirectory() as td:
            missing = Path(td) / "nope"
            self.assertTrue(_mod.claimable(missing))
            foreign = Path(td) / "foreign-skill"
            foreign.mkdir()
            self.assertFalse(_mod.claimable(foreign))
            managed = Path(td) / "managed-skill"
            managed.mkdir()
            (managed / _mod.ORIGIN).write_text("{}", encoding="utf-8")
            self.assertTrue(_mod.claimable(managed))


class TestMaterializeFlat(unittest.TestCase):
    """A skills path that IS a skill (root SKILL.md — single-skill repo)
    emits as <prefix>-<dir-name>, alongside any */SKILL.md children."""

    def _repo(self):
        return {"name": "owner/repo", "prefix": "vid"}

    def _skills_dir(self, td):
        return Path(td) / "out"

    def test_root_skill_emits(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "claude-motion-director"
            src.mkdir()
            (src / "SKILL.md").write_text(
                "---\nname: motion-director\n---\n\n# Body\n", encoding="utf-8")
            (src / "references").mkdir()
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(self._repo(), src, ".", src,
                                  self._skills_dir(td), "abc", report)
            target = self._skills_dir(td) / "vid-claude-motion-director"
            self.assertTrue((target / "SKILL.md").is_file())
            fm, _ = _mod.parse_frontmatter(
                (target / "SKILL.md").read_text(encoding="utf-8"))
            self.assertEqual(fm["name"], "vid-claude-motion-director")
            self.assertTrue((target / _mod.ORIGIN).exists())
            self.assertEqual(report["warnings"], [])

    def test_root_skill_and_children_both_emit(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "repo"
            src.mkdir()
            (src / "SKILL.md").write_text("# Root\n", encoding="utf-8")
            child = src / "child-skill"
            child.mkdir()
            (child / "SKILL.md").write_text("# Child\n", encoding="utf-8")
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(self._repo(), src, ".", src,
                                  self._skills_dir(td), None, report)
            self.assertTrue((self._skills_dir(td) / "vid-repo").is_dir())
            self.assertTrue((self._skills_dir(td) / "vid-child-skill").is_dir())

    def test_dir_of_skills_unchanged(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "skills"
            src.mkdir()
            (src / "one").mkdir()
            (src / "one" / "SKILL.md").write_text("# One\n", encoding="utf-8")
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(self._repo(), src, "skills", src,
                                  self._skills_dir(td), None, report)
            self.assertTrue((self._skills_dir(td) / "vid-one").is_dir())
            self.assertEqual(report["warnings"], [])

    def test_empty_path_warns(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "skills"
            src.mkdir()
            (src / "README.md").write_text("# nothing\n", encoding="utf-8")
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(self._repo(), src, "skills", src,
                                  self._skills_dir(td), None, report)
            self.assertEqual(len(report["warnings"]), 1)

    def test_sibling_skills_path_excluded_from_root_copy(self):
        """Mixed repo (root SKILL.md + declared skills/ dir): the root emit
        must not carry the nested skills/ tree the other path maps separately."""
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "repo"
            src.mkdir()
            (src / "SKILL.md").write_text("# Root\n", encoding="utf-8")
            nested = src / "skills" / "child"
            nested.mkdir(parents=True)
            (nested / "SKILL.md").write_text("# Child\n", encoding="utf-8")
            repo = dict(self._repo(), skills_paths=[".", "skills"])
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(repo, src, ".", src,
                                  self._skills_dir(td), None, report)
            target = self._skills_dir(td) / "vid-repo"
            self.assertTrue(target.is_dir())
            self.assertFalse((target / "skills").exists(),
                             "declared sibling skills path leaked into root emit")
            _mod.materialize_flat(repo, src / "skills", "skills", src,
                                  self._skills_dir(td), None, report)
            self.assertTrue((self._skills_dir(td) / "vid-child").is_dir())

    def test_same_target_second_emit_skipped(self):
        """A second emit slugging to the same target must not silently
        overwrite — the first emit wins, the second lands in skipped."""
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "repo"
            src.mkdir()
            (src / "SKILL.md").write_text("# Root\n", encoding="utf-8")
            child = src / "repo"
            child.mkdir()
            (child / "SKILL.md").write_text("# Same-name child\n", encoding="utf-8")
            report = {"mapped": [], "skipped": [], "warnings": []}
            _mod.materialize_flat(self._repo(), src, ".", src,
                                  self._skills_dir(td), None, report)
            mapped = [m["skill"] for m in report["mapped"]]
            self.assertEqual(mapped.count("vid-repo"), 1)
            self.assertTrue(any(s["target"] == "vid-repo"
                                and "already emitted" in s["reason"]
                                for s in report["skipped"]))
            body = (self._skills_dir(td) / "vid-repo" / "SKILL.md") \
                .read_text(encoding="utf-8")
            self.assertIn("# Root", body)


class TestDetect(unittest.TestCase):
    def test_root_skill_repo_suggests_dot(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td) / "SKILL.md").write_text("# Skill\n", encoding="utf-8")
            args = type("A", (), {"path": td})()
            out = _mod.cmd_detect(args)
            self.assertEqual(out["suggested"]["layout"], "flat")
            self.assertEqual(out["suggested"]["skills_paths"], ["."])


if __name__ == "__main__":
    unittest.main()
