#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""direction_memory.py — deterministic project memory helper for cdo-ux video work.

Commands:
  init       create memory from the template — legacy project memories live at
             direction-memory/{slug}.yaml; series layers live at
             direction-memory/{themes,epics,stories}/{slug}.yaml
  validate   check memory sections and shapes against the template schema
  show       print the memory as JSON
  append     append a decision/note/open_question row without rewriting history
  link       record an artifact path in artifacts.<name>
  upsert     merge locked_direction or upsert a keyed platform/scene/export row
  slugify    print the canonical project slug for a key or title

Usage:
  uv run direction_memory.py init --project-root ROOT --from-key KEY [--title T]
  uv run direction_memory.py upsert --project-root ROOT --project-slug SLUG \
      --section platform_matrix --key vertical_social --data '{"aspect":"9:16"}'
  uv run direction_memory.py validate --project-root ROOT --project-slug SLUG

Exit codes: 0=ok, 1=not found/invalid, 2=usage/runtime error
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

try:
    import yaml
except ImportError:
    print("error: pyyaml is required (PEP 723 dependency)", file=sys.stderr)
    sys.exit(2)

try:
    from backlogindex import entries_by_key
    from cardlayout import card_frontmatter, confirmed_card
except ImportError:
    entries_by_key = None
    card_frontmatter = None
    confirmed_card = None

FINAL_EXPORT_STATUSES = {"approved", "final", "ready", "ready_for_export",
                         "export_ready", "handed_off"}

SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9\-]*$")
APPEND_TYPES = {"decision": "decisions", "note": "notes",
                "open_question": "open_questions"}
UPSERT_SECTIONS = {"locked_direction", "platform_matrix", "scene_directions",
                   "exports"}
ROW_KEYS = {"platform_matrix": "platform", "scene_directions": "id",
            "exports": "key"}
METADATA_KEYS = {"schema_version"}


def emit(result, code=0, out=None):
    blob = json.dumps(result, indent=2)
    if out:
        Path(out).write_text(blob, encoding="utf-8")
    else:
        print(blob)
    sys.exit(code)


def slugify_text(value):
    text = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-zA-Z0-9]+", "-", text).strip("-").lower()
    return re.sub(r"-+", "-", text)


def parse_args():
    p = argparse.ArgumentParser(description="Manage cdo-ux video direction memory.")
    p.add_argument("command", choices=["init", "validate", "show", "append", "link",
                                       "upsert", "slugify", "chain"])
    p.add_argument("--project-root",
                   help="project working directory; not needed for slugify")
    p.add_argument("--orchestration-dir",
                   help="default: cdo.orchestration_dir from {project-root}/_bmad/config.yaml, "
                        "then {project-root}/docs/orchestration")
    p.add_argument("--project-slug", help="canonical lowercase kebab-case project/series slug")
    p.add_argument("--layer", choices=["project", "theme", "epic", "story"],
                   default="project",
                   help="memory hierarchy layer; project keeps the legacy flat path")
    p.add_argument("--parent-theme", default="",
                   help="parent theme slug for epic/story memory")
    p.add_argument("--parent-epic", default="",
                   help="parent epic slug for story memory")
    p.add_argument("--from-key", default="", help="card key used to derive the canonical slug")
    p.add_argument("--input", default="", help="text to slugify")
    p.add_argument("--title", default="")
    p.add_argument("--card-key", default="")
    p.add_argument("--template",
                   default=str(Path(__file__).parent.parent / "assets" /
                               "direction-memory.template.yaml"))
    p.add_argument("--type", choices=sorted(APPEND_TYPES))
    p.add_argument("--text")
    p.add_argument("--source", default="")
    p.add_argument("--reason", default="")
    p.add_argument("--artifact", help="artifact key from the template's artifacts mapping")
    p.add_argument("--path")
    p.add_argument("--section", choices=sorted(UPSERT_SECTIONS))
    p.add_argument("--key")
    p.add_argument("--data", help="JSON object merged into locked_direction or a keyed row")
    p.add_argument("--verbose", action="store_true")
    p.add_argument("-o", "--output")
    return p.parse_args()


def load_yaml_file(path):
    try:
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise ValueError(f"invalid yaml: {e}")


def load_template(args):
    template = Path(args.template)
    if not template.is_file():
        emit({"errors": [f"template not found: {template}"]}, 2, args.output)
    try:
        data = load_yaml_file(template)
    except ValueError as e:
        emit({"errors": [f"invalid template: {e}"]}, 2, args.output)
    if not isinstance(data, dict):
        emit({"errors": ["template must be a YAML mapping"]}, 2, args.output)
    return data


def memory_sections(template):
    return [key for key in template if key not in METADATA_KEYS]


def resolve_orchestration(root, override):
    if override:
        raw = override.replace("{project-root}", str(root))
    else:
        raw = "{project-root}/docs/orchestration"
        cfg_path = root / "_bmad" / "config.yaml"
        if cfg_path.is_file():
            cfg = load_yaml_file(cfg_path)
            raw = str((cfg.get("cdo") or {}).get("orchestration_dir") or raw)
        raw = raw.replace("{project-root}", str(root))
    path = Path(raw)
    return path.resolve() if path.is_absolute() else (root / path).resolve()


def command_slug(args):
    if args.project_slug:
        slug = args.project_slug
    elif args.from_key:
        slug = slugify_text(args.from_key)
    elif args.command == "chain" and args.key:
        slug = slugify_text(args.key)
    elif args.command == "init" and args.title:
        slug = slugify_text(args.title)
    else:
        emit({"errors": ["--project-slug is required unless --from-key is supplied"]}, 2,
             args.output)
    if not slug:
        emit({"errors": ["could not derive a non-empty project slug"]}, 2, args.output)
    if not SLUG_RE.match(slug):
        emit({"errors": ["invalid project slug — use slugify or supply lowercase letters, digits, hyphens"]},
             2, args.output)
    return slug


def memory_slug(args):
    """Namespace epic memory by theme so same-named epics do not collide."""
    slug = command_slug(args)
    if args.layer == "epic" and args.parent_theme:
        return f"{args.parent_theme}--{slug}"
    return slug


def paths(args):
    if not args.project_root:
        emit({"errors": ["--project-root is required for this command"]}, 2, args.output)
    root = Path(args.project_root).resolve()
    orch = resolve_orchestration(root, args.orchestration_dir)
    slug = memory_slug(args)
    mem_dir = orch / "direction-memory"
    if args.layer == "project":
        return mem_dir / f"{slug}.yaml", slug
    dirname = {"theme": "themes", "epic": "epics", "story": "stories"}[args.layer]
    return mem_dir / dirname / f"{slug}.yaml", slug


def atomic_write_text(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="",
                                         dir=path.parent, delete=False) as tmp:
            tmp_name = tmp.name
            tmp.write(text)
            tmp.flush()
            os.fsync(tmp.fileno())
        os.replace(tmp_name, path)
    except Exception:
        if tmp_name:
            try:
                Path(tmp_name).unlink(missing_ok=True)
            except OSError:
                pass
        raise


def dump_memory(path, data):
    atomic_write_text(path, yaml.safe_dump(data, sort_keys=False, allow_unicode=True))


def validate_data(data, template, expected_slug=None):
    errors = []
    if not isinstance(data, dict):
        return ["memory must be a YAML mapping"]
    for key in memory_sections(template):
        if key not in data:
            errors.append(f"missing required section: {key}")
            continue
        expected = template.get(key)
        actual = data[key]
        if isinstance(expected, dict) and not isinstance(actual, dict):
            errors.append(f"section {key} must be a mapping")
        if isinstance(expected, list) and not isinstance(actual, list):
            errors.append(f"section {key} must be a list")
    project = data.get("project")
    if isinstance(project, dict) and not project.get("slug"):
        errors.append("project.slug is empty")
    elif expected_slug and isinstance(project, dict) and project.get("slug") != expected_slug:
        errors.append(f"project.slug does not match memory filename: {expected_slug}")
    for key in memory_sections(template):
        if not isinstance(template.get(key), list):
            continue
        rows = data.get(key)
        if isinstance(rows, list):
            bad = [i for i, row in enumerate(rows) if not isinstance(row, dict)]
            errors.extend(f"{key}[{i}] must be a mapping" for i in bad)
    return errors


def parse_json_object(raw):
    try:
        value = json.loads(raw or "")
    except json.JSONDecodeError as e:
        raise ValueError(f"--data must be a JSON object: {e}")
    if not isinstance(value, dict):
        raise ValueError("--data must be a JSON object")
    return value


def validate_against_template_shape(value, shape, label):
    if isinstance(shape, dict):
        if not isinstance(value, dict):
            return [f"{label} must be a mapping"]
        errors = []
        for key, item in value.items():
            if key not in shape:
                errors.append(f"unknown {label} field: {key}")
            else:
                errors.extend(validate_against_template_shape(item, shape[key],
                                                              f"{label}.{key}"))
        return errors
    if isinstance(shape, list) and not isinstance(value, list):
        return [f"{label} must be a list"]
    if isinstance(shape, str) and not isinstance(value, str):
        return [f"{label} must be a string"]
    return []


def editorial_review_mode(orch, card_key):
    """Resolve the authoritative mode from the confirmed card, falling back
    to indexed backlog metadata for legacy memories. No prompt inference."""
    if not card_key or entries_by_key is None or confirmed_card is None:
        return None
    card = confirmed_card(orch, card_key)
    if card:
        fm = card_frontmatter(card.read_text(encoding="utf-8", errors="replace"))
        mode = fm.get("editorial_review")
        if mode:
            return mode
    entry = entries_by_key(orch / "backlogs").get(card_key)
    return (entry or {}).get("editorial_review")


def editorial_review_recorded(data, row):
    """A review is recorded by the existing review-log artifact link or by
    explicit editorial_review metadata carried on the export row."""
    artifacts = data.get("artifacts") if isinstance(data.get("artifacts"), dict) else {}
    if str(artifacts.get("review_log") or "").strip():
        return True
    review = row.get("editorial_review")
    if isinstance(review, dict):
        return bool(review.get("status") or review.get("reviewer") or review.get("outcome"))
    return bool(str(review or "").strip())


def export_gate_error(data, orch, section, key, payload):
    """Hard pre-export blocker: a required editorial review must be recorded
    before an export row may enter a final/readiness status."""
    if section != "exports":
        return None
    rows = data.get("exports") if isinstance(data.get("exports"), list) else []
    merged = dict(payload)
    merged["key"] = key
    for row in rows:
        if isinstance(row, dict) and row.get("key") == key:
            merged = {**row, **payload, "key": key}
            break
    if str(merged.get("status") or "").strip().lower() not in FINAL_EXPORT_STATUSES:
        return None
    project = data.get("project") if isinstance(data.get("project"), dict) else {}
    mode = editorial_review_mode(orch, project.get("card_key"))
    if str(mode or "").strip().lower() != "required" or editorial_review_recorded(data, merged):
        return None
    return ("editorial_review_required: confirmed card requires editorial review; "
            "record it by linking artifacts.review_log or carrying editorial_review "
            "metadata on the export row before marking it final/approved")


def upsert(data, template, section, key, payload):
    if section == "locked_direction":
        shape = template.get("locked_direction") or {}
        errors = validate_against_template_shape(payload, shape, "locked_direction")
        if errors:
            return errors
        locked = data.setdefault("locked_direction", {})
        for field, value in payload.items():
            if isinstance(value, dict) and isinstance(locked.get(field), dict):
                locked[field].update(value)
            else:
                locked[field] = value
        return []

    key_field = ROW_KEYS[section]
    if not key:
        return [f"upsert --section {section} requires --key"]
    if payload.get(key_field) not in (None, key):
        return [f"--data {key_field} does not match --key"]
    rows = data.setdefault(section, [])
    if not isinstance(rows, list):
        return [f"section {section} must be a list"]
    row = dict(payload)
    row[key_field] = key
    for existing in rows:
        if isinstance(existing, dict) and existing.get(key_field) == key:
            existing.update(row)
            return []
    rows.append(row)
    return []


def require_memory(args, path, template):
    if not path.is_file():
        emit({"status": "missing", "errors": [f"memory not found: {path}"]}, 1,
             args.output)
    try:
        data = load_yaml_file(path)
    except ValueError as e:
        emit({"status": "invalid", "errors": [str(e)]}, 1, args.output)
    return data


def save_validated(data, path, template, args):
    errors = validate_data(data, template, path.stem)
    if errors:
        emit({"status": "invalid", "memory": str(path), "errors": errors}, 1,
             args.output)
    data.setdefault("project", {})["updated"] = time.strftime("%Y-%m-%d")
    dump_memory(path, data)


def main():
    args = parse_args()

    if args.command == "slugify":
        source = args.input or args.from_key or args.title
        slug = slugify_text(source)
        if not slug:
            emit({"errors": ["could not derive a non-empty slug from input"]}, 2,
                 args.output)
        emit({"status": "ok", "input": source, "slug": slug}, 0, args.output)

    template = load_template(args)
    path, slug = paths(args)
    orch = resolve_orchestration(Path(args.project_root).resolve(), args.orchestration_dir)
    if args.verbose:
        print(f"memory: {path}", file=sys.stderr)

    if args.command == "init":
        if path.is_file():
            data = require_memory(args, path, template)
            project = data.get("project", {}) if isinstance(data, dict) else {}
            mismatches = []
            if args.parent_theme and project.get("parent_theme") not in (None, "", args.parent_theme):
                mismatches.append(f"parent_theme is {project.get('parent_theme')}, not {args.parent_theme}")
            if args.parent_epic and project.get("parent_epic") not in (None, "", args.parent_epic):
                mismatches.append(f"parent_epic is {project.get('parent_epic')}, not {args.parent_epic}")
            if mismatches:
                emit({"status": "parent-mismatch", "memory": str(path),
                      "errors": mismatches}, 1, args.output)
            emit({"status": "exists", "memory": str(path),
                  "project": project}, 0, args.output)
        data = dict(template)
        data["project"] = {
            "slug": slug,
            "title": args.title or slug,
            "card_key": args.card_key or args.from_key,
            "updated": time.strftime("%Y-%m-%d"),
            "layer": args.layer,
        }
        if args.parent_theme:
            data["project"]["parent_theme"] = args.parent_theme
        if args.parent_epic:
            data["project"]["parent_epic"] = args.parent_epic
        dump_memory(path, data)
        emit({"status": "initialized", "memory": str(path), "project_slug": slug},
             0, args.output)

    if args.command == "chain":
        try:
            from backlogindex import entries_by_key
        except ImportError:
            emit({"errors": ["backlogindex.py missing beside direction_memory.py"]}, 2, args.output)
        chain_root = Path(args.project_root).resolve()
        chain_orch = resolve_orchestration(chain_root, args.orchestration_dir)
        chain_mem = chain_orch / "direction-memory"
        entry = entries_by_key(chain_orch / "backlogs").get(args.key)
        if not entry:
            emit({"status": "missing", "errors": [f"backlog key not found: {args.key}"]}, 1, args.output)
        theme = entry.get("theme") or args.parent_theme
        epic = entry.get("epic") or args.parent_epic
        story_slug = slugify_text(args.key)
        epic_slug = f"{theme}--{epic}" if theme and epic else None
        rows, missing, parent_errors = [], [], []
        for layer, item_slug in (("theme", theme), ("epic", epic_slug), ("story", story_slug)):
            if not item_slug:
                continue
            mp = chain_mem / {"theme": "themes", "epic": "epics", "story": "stories"}[layer] / f"{item_slug}.yaml"
            rows.append({"layer": layer, "slug": item_slug, "path": str(mp), "exists": mp.is_file()})
            if not mp.is_file():
                missing.append(str(mp))
        if epic_slug:
            epic_file = chain_mem / "epics" / f"{epic_slug}.yaml"
            if epic_file.is_file():
                edata = load_yaml_file(epic_file)
                actual = (edata.get("project") or {}).get("parent_theme")
                if actual != theme:
                    parent_errors.append(f"epic parent_theme is {actual}, expected {theme}")
        emit({"status": "ok" if not missing and not parent_errors else "incomplete",
              "key": args.key, "theme": theme, "epic": epic,
              "chain": rows, "missing": missing, "parent_errors": parent_errors},
             0 if not missing and not parent_errors else 1, args.output)

    data = require_memory(args, path, template)

    if args.command == "validate":
        errors = validate_data(data, template, path.stem)
        emit({"status": "valid" if not errors else "invalid",
              "memory": str(path), "errors": errors}, 0 if not errors else 1,
             args.output)

    if args.command == "show":
        emit({"status": "ok", "memory": str(path), "data": data}, 0, args.output)

    if args.command == "append":
        if not args.type or not args.text:
            emit({"errors": ["append requires --type and --text"]}, 2, args.output)
        row = {"date": time.strftime("%Y-%m-%d"), "source": args.source}
        if args.type == "decision":
            row.update({"decision": args.text, "reason": args.reason})
        elif args.type == "open_question":
            row["question"] = args.text
        else:
            row["note"] = args.text
        target = data.setdefault(APPEND_TYPES[args.type], [])
        if not isinstance(target, list):
            emit({"status": "invalid", "errors": [f"{APPEND_TYPES[args.type]} must be a list"]},
                 1, args.output)
        target.append(row)
        save_validated(data, path, template, args)
        emit({"status": "appended", "type": args.type, "memory": str(path)}, 0,
             args.output)

    if args.command == "link":
        if not args.artifact or not args.path:
            emit({"errors": ["link requires --artifact and --path"]}, 2, args.output)
        valid_artifacts = sorted((template.get("artifacts") or {}).keys())
        if args.artifact not in valid_artifacts:
            emit({"errors": [f"unknown artifact: {args.artifact} — available: {', '.join(valid_artifacts)}"]},
                 2, args.output)
        artifacts = data.setdefault("artifacts", {})
        if not isinstance(artifacts, dict):
            emit({"status": "invalid", "errors": ["artifacts must be a mapping"]}, 1,
                 args.output)
        artifacts[args.artifact] = args.path
        save_validated(data, path, template, args)
        emit({"status": "linked", "artifact": args.artifact,
              "path": args.path, "memory": str(path)}, 0, args.output)

    if args.command == "upsert":
        if not args.section or args.data is None:
            emit({"errors": ["upsert requires --section and --data"]}, 2, args.output)
        try:
            payload = parse_json_object(args.data)
        except ValueError as e:
            emit({"errors": [str(e)]}, 2, args.output)
        gate_error = export_gate_error(data, orch, args.section, args.key, payload)
        if gate_error:
            emit({"status": "blocked", "reason": "editorial_review_required",
                  "errors": [gate_error], "memory": str(path)}, 1, args.output)
        errors = upsert(data, template, args.section, args.key, payload)
        if errors:
            emit({"status": "invalid", "errors": errors}, 1, args.output)
        save_validated(data, path, template, args)
        emit({"status": "upserted", "section": args.section,
              "key": args.key, "memory": str(path)}, 0, args.output)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
