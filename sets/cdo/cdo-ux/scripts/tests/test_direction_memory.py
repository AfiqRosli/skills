"""Tests for direction_memory.py — run: uv run --with pyyaml -m unittest discover -s scripts/tests"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT = Path(__file__).parent.parent / "direction_memory.py"
ASSETS = Path(__file__).parent.parent.parent / "assets"


def run_memory(root: Path | None, command: str, *extra):
    args = [sys.executable, str(SCRIPT), command]
    if root is not None:
        args.extend(["--project-root", str(root)])
    args.extend(extra)
    proc = subprocess.run(args, capture_output=True, text=True)
    return proc, json.loads(proc.stdout) if proc.stdout else None


class TestDirectionMemory(unittest.TestCase):
    def test_init_validate_append_and_link(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc, data = run_memory(root, "init", "--project-slug", "launch-film",
                                    "--title", "Launch film")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            memory = root / "docs" / "orchestration" / "direction-memory" / "launch-film.yaml"
            self.assertTrue(memory.is_file())

            proc, data = run_memory(root, "validate", "--project-slug", "launch-film")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["status"], "valid")

            proc, data = run_memory(
                root, "append", "--project-slug", "launch-film",
                "--type", "decision", "--text", "Use the green-dot handoff",
                "--reason", "reference grammar supports it", "--source", "LOOK.md")
            self.assertEqual(proc.returncode, 0, proc.stderr)

            proc, data = run_memory(
                root, "link", "--project-slug", "launch-film",
                "--artifact", "shotlist", "--path", "projects/launch-film/docs/shotlist.md")
            self.assertEqual(proc.returncode, 0, proc.stderr)

            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            self.assertEqual(stored["decisions"][0]["decision"], "Use the green-dot handoff")
            self.assertEqual(stored["artifacts"]["shotlist"],
                             "projects/launch-film/docs/shotlist.md")
            self.assertEqual(stored["exports"], [])

    def test_slugify_and_init_from_key_are_canonical(self):
        proc, data = run_memory(None, "slugify", "--input", "S12 — Launch Film: Hero Cut!")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(data["slug"], "s12-launch-film-hero-cut")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc, data = run_memory(root, "init", "--from-key", "S12",
                                    "--title", "Launch Film: Hero Cut!")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(data["project_slug"], "s12")
            memory = Path(data["memory"])
            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            self.assertEqual(stored["project"]["card_key"], "S12")
            self.assertEqual(stored["project"]["title"], "Launch Film: Hero Cut!")

    def test_upsert_locked_platform_scene_and_export_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_memory(root, "init", "--project-slug", "launch-film")
            operations = [
                ("locked_direction", None,
                 {"audience_takeaway": "The product saves a launch team a day",
                  "banned_looks": ["template slop"]}),
                ("platform_matrix", "vertical_social",
                 {"aspect": "9:16", "duration": 15, "hook_frame": "first pain moment"}),
                ("scene_directions", "opening",
                 {"purpose": "earn attention", "subject_action": "creator reaches for the export"}),
                ("exports", "vertical-v1",
                 {"platform": "vertical_social", "aspect": "9:16", "duration": 15,
                  "path": "exports/vertical-v1.mp4", "status": "rendered"}),
            ]
            for section, key, payload in operations:
                args = ["--section", section]
                if key:
                    args.extend(["--key", key])
                args.extend(["--data", json.dumps(payload)])
                proc, data = run_memory(root, "upsert", "--project-slug", "launch-film", *args)
                self.assertEqual(proc.returncode, 0, proc.stderr)

            memory = root / "docs" / "orchestration" / "direction-memory" / "launch-film.yaml"
            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            self.assertEqual(stored["locked_direction"]["audience_takeaway"],
                             "The product saves a launch team a day")
            self.assertEqual(stored["platform_matrix"][0]["platform"], "vertical_social")
            self.assertEqual(stored["scene_directions"][0]["id"], "opening")
            self.assertEqual(stored["exports"][0]["key"], "vertical-v1")

            proc, data = run_memory(
                root, "upsert", "--project-slug", "launch-film",
                "--section", "exports", "--key", "vertical-v1",
                "--data", json.dumps({"status": "approved"}))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            self.assertEqual(len(stored["exports"]), 1)
            self.assertEqual(stored["exports"][0]["status"], "approved")

    def test_upsert_rejects_unknown_locked_field(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_memory(root, "init", "--project-slug", "launch-film")
            proc, data = run_memory(
                root, "upsert", "--project-slug", "launch-film",
                "--section", "locked_direction",
                "--data", json.dumps({"vibe": "premium"}))
            self.assertEqual(proc.returncode, 1)
            self.assertIn("unknown locked_direction field", data["errors"][0])

    def test_validate_uses_template_as_schema_source(self):
        template = yaml.safe_load((ASSETS / "direction-memory.template.yaml").read_text(encoding="utf-8"))
        self.assertEqual(template["schema_version"], 3)
        self.assertIn("exports", template)
        direction_map = yaml.safe_load((ASSETS / "direction-map.yaml").read_text(encoding="utf-8"))
        self.assertNotIn("required_memory_sections", direction_map)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_memory(root, "init", "--project-slug", "launch-film")
            memory = root / "docs" / "orchestration" / "direction-memory" / "launch-film.yaml"
            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            del stored["notes"]
            memory.write_text(yaml.safe_dump(stored), encoding="utf-8")
            proc, data = run_memory(root, "validate", "--project-slug", "launch-film")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("missing required section: notes", data["errors"])

    def test_orchestration_dir_comes_from_project_config(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg_dir = root / "_bmad"
            cfg_dir.mkdir()
            (cfg_dir / "config.yaml").write_text(
                "cdo:\n  orchestration_dir: '{project-root}/ops/orchestration'\n",
                encoding="utf-8")
            proc, data = run_memory(root, "init", "--project-slug", "launch-film")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertTrue((root / "ops" / "orchestration" / "direction-memory" /
                             "launch-film.yaml").is_file())

    def test_validate_rejects_slug_filename_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_memory(root, "init", "--project-slug", "launch-film")
            memory = root / "docs" / "orchestration" / "direction-memory" / "launch-film.yaml"
            stored = yaml.safe_load(memory.read_text(encoding="utf-8"))
            stored["project"]["slug"] = "other-project"
            memory.write_text(yaml.safe_dump(stored), encoding="utf-8")
            proc, data = run_memory(root, "validate", "--project-slug", "launch-film")
            self.assertEqual(proc.returncode, 1)
            self.assertIn("does not match memory filename", data["errors"][0])

    def test_missing_memory_is_not_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_memory(Path(tmp), "validate", "--project-slug", "absent")
            self.assertEqual(proc.returncode, 1)
            self.assertEqual(data["status"], "missing")

    def test_unknown_artifact_names_available_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            run_memory(root, "init", "--project-slug", "launch-film")
            proc, data = run_memory(root, "link", "--project-slug", "launch-film",
                                    "--artifact", "final_render", "--path", "x.mp4")
            self.assertEqual(proc.returncode, 2)
            self.assertIn("available:", data["errors"][0])
            self.assertIn("shotlist", data["errors"][0])

    def test_invalid_slug_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc, data = run_memory(Path(tmp), "init", "--project-slug", "Bad Slug")
            self.assertEqual(proc.returncode, 2)
            self.assertIn("invalid project slug", data["errors"][0])

    def test_theme_epic_story_layer_paths_and_parent_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cases = [
                ("theme", "365-daily-content", "themes", []),
                ("epic", "instagram-reels", "epics",
                 ["--parent-theme", "365-daily-content"]),
                ("story", "ux365-igr-w01", "stories",
                 ["--parent-theme", "365-daily-content",
                  "--parent-epic", "instagram-reels"]),
            ]
            for layer, slug, dirname, extra in cases:
                proc, data = run_memory(
                    root, "init", "--project-slug", slug, "--layer", layer,
                    "--title", slug.replace("-", " ").title(), *extra)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                expected = (root / "docs" / "orchestration" /
                            "direction-memory" / dirname / f"{slug}.yaml")
                self.assertTrue(expected.is_file())
                proc, data = run_memory(root, "validate", "--project-slug", slug,
                                        "--layer", layer)
                self.assertEqual(proc.returncode, 0, proc.stderr)
            stored = yaml.safe_load(
                (root / "docs" / "orchestration" / "direction-memory" /
                 "stories" / "ux365-igr-w01.yaml").read_text(encoding="utf-8"))
            self.assertEqual(stored["project"]["parent_theme"], "365-daily-content")
            self.assertEqual(stored["project"]["parent_epic"], "instagram-reels")


if __name__ == "__main__":
    unittest.main()
