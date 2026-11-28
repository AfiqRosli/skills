"""Tests for analyze_sources.py"""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from analyze_sources import (  # noqa: E402
    resolve_inputs,
    detect_doc_type,
    suggest_groups,
    analyze,
)


class TempDirCase(unittest.TestCase):
    """Creates a temp directory with sample files for each test."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        d = Path(self._tmp.name)
        (d / "product-brief-foo.md").write_text("# Product Brief\nContent here")
        (d / "product-brief-foo-discovery-notes.md").write_text("# Discovery\nNotes")
        (d / "architecture-doc.md").write_text("# Architecture\nDesign here")
        (d / "research-report.md").write_text("# Research\nFindings")
        (d / "random.txt").write_text("Some text content")
        (d / "image.png").write_bytes(b"\x89PNG")
        sub = d / "subdir"
        sub.mkdir()
        (sub / "prd-v2.md").write_text("# PRD\nRequirements")
        skip = d / "node_modules"
        skip.mkdir()
        (skip / "junk.md").write_text("Should be skipped")
        self.temp_dir = str(d)


class TestResolveInputs(TempDirCase):
    def test_single_file(self):
        f = str(Path(self.temp_dir) / "product-brief-foo.md")
        result = resolve_inputs([f])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].name, "product-brief-foo.md")

    def test_folder_recursion(self):
        result = resolve_inputs([self.temp_dir])
        names = {f.name for f in result}
        self.assertIn("product-brief-foo.md", names)
        self.assertIn("prd-v2.md", names)
        self.assertIn("random.txt", names)

    def test_folder_skips_excluded_dirs(self):
        result = resolve_inputs([self.temp_dir])
        names = {f.name for f in result}
        self.assertNotIn("junk.md", names)

    def test_folder_skips_non_text_files(self):
        result = resolve_inputs([self.temp_dir])
        names = {f.name for f in result}
        self.assertNotIn("image.png", names)

    def test_glob_pattern(self):
        pattern = str(Path(self.temp_dir) / "product-brief-*.md")
        result = resolve_inputs([pattern])
        self.assertEqual(len(result), 2)
        names = {f.name for f in result}
        self.assertIn("product-brief-foo.md", names)
        self.assertIn("product-brief-foo-discovery-notes.md", names)

    def test_deduplication(self):
        f = str(Path(self.temp_dir) / "product-brief-foo.md")
        result = resolve_inputs([f, f, f])
        self.assertEqual(len(result), 1)

    def test_mixed_inputs(self):
        file_path = str(Path(self.temp_dir) / "architecture-doc.md")
        folder_path = str(Path(self.temp_dir) / "subdir")
        result = resolve_inputs([file_path, folder_path])
        names = {f.name for f in result}
        self.assertIn("architecture-doc.md", names)
        self.assertIn("prd-v2.md", names)

    def test_nonexistent_path(self):
        result = resolve_inputs(["/nonexistent/path/file.md"])
        self.assertEqual(len(result), 0)


class TestDetectDocType(unittest.TestCase):
    def test_detection(self):
        cases = [
            ("product-brief-foo.md", "product-brief"),
            ("product_brief_bar.md", "product-brief"),
            ("foo-discovery-notes.md", "discovery-notes"),
            ("foo-discovery_notes.md", "discovery-notes"),
            ("architecture-overview.md", "architecture-doc"),
            ("my-prd.md", "prd"),
            ("research-report-q4.md", "research-report"),
            ("foo-distillate.md", "distillate"),
            ("changelog.md", "changelog"),
            ("readme.md", "readme"),
            ("api-spec.md", "specification"),
            ("design-doc-v2.md", "design-doc"),
            ("meeting-notes-2026.md", "meeting-notes"),
            ("brainstorm-session.md", "brainstorming"),
            ("user-interview-notes.md", "interview-notes"),
            ("random-file.md", "unknown"),
        ]
        for filename, expected in cases:
            with self.subTest(filename=filename):
                self.assertEqual(detect_doc_type(filename), expected)


class TestSuggestGroups(TempDirCase):
    def test_groups_brief_with_discovery_notes(self):
        files = [
            Path(self.temp_dir) / "product-brief-foo.md",
            Path(self.temp_dir) / "product-brief-foo-discovery-notes.md",
        ]
        groups = suggest_groups(files)
        paired = [g for g in groups if len(g["files"]) > 1]
        self.assertEqual(len(paired), 1)
        filenames = {f["filename"] for f in paired[0]["files"]}
        self.assertIn("product-brief-foo.md", filenames)
        self.assertIn("product-brief-foo-discovery-notes.md", filenames)

    def test_standalone_files(self):
        files = [
            Path(self.temp_dir) / "architecture-doc.md",
            Path(self.temp_dir) / "research-report.md",
        ]
        groups = suggest_groups(files)
        self.assertEqual(len(groups), 2)
        for g in groups:
            self.assertEqual(len(g["files"]), 1)

    def test_mixed_grouped_and_standalone(self):
        files = [
            Path(self.temp_dir) / "product-brief-foo.md",
            Path(self.temp_dir) / "product-brief-foo-discovery-notes.md",
            Path(self.temp_dir) / "architecture-doc.md",
        ]
        groups = suggest_groups(files)
        paired = [g for g in groups if len(g["files"]) > 1]
        standalone = [g for g in groups if len(g["files"]) == 1]
        self.assertEqual(len(paired), 1)
        self.assertEqual(len(standalone), 1)


class TestAnalyze(TempDirCase):
    def test_basic_analysis(self):
        f = str(Path(self.temp_dir) / "product-brief-foo.md")
        output_file = str(Path(self.temp_dir) / "output.json")
        analyze([f], output_file)
        result = json.loads(Path(output_file).read_text())
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["summary"]["total_files"], 1)
        self.assertEqual(result["files"][0]["doc_type"], "product-brief")
        self.assertGreater(result["files"][0]["estimated_tokens"], 0)

    def test_routing_single_small_input(self):
        f = str(Path(self.temp_dir) / "product-brief-foo.md")
        output_file = str(Path(self.temp_dir) / "output.json")
        analyze([f], output_file)
        result = json.loads(Path(output_file).read_text())
        self.assertEqual(result["routing"]["recommendation"], "single")

    def test_routing_fanout_many_files(self):
        for i in range(5):
            (Path(self.temp_dir) / f"doc-{i}.md").write_text("x" * 1000)
        output_file = str(Path(self.temp_dir) / "output.json")
        analyze([self.temp_dir], output_file)
        result = json.loads(Path(output_file).read_text())
        self.assertEqual(result["routing"]["recommendation"], "fan-out")

    def test_folder_analysis(self):
        output_file = str(Path(self.temp_dir) / "output.json")
        analyze([self.temp_dir], output_file)
        result = json.loads(Path(output_file).read_text())
        self.assertEqual(result["status"], "ok")
        self.assertGreaterEqual(result["summary"]["total_files"], 4)
        self.assertGreater(len(result["groups"]), 0)

    def test_no_files_found(self):
        output_file = os.path.join(self.temp_dir, "test_analyze_empty.json")
        analyze(["/nonexistent/path"], output_file)
        result = json.loads(Path(output_file).read_text())
        self.assertEqual(result["status"], "error")

    def test_stdout_output(self):
        f = str(Path(self.temp_dir) / "product-brief-foo.md")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            analyze([f])
        result = json.loads(buf.getvalue())
        self.assertEqual(result["status"], "ok")


if __name__ == "__main__":
    unittest.main()
