#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml"]
# ///
"""Shared backlog filesystem index for cdo scripts.

Backlogs may be flat (`backlogs/code.md`) or foldered by department,
theme, and epic (`backlogs/ux/365-daily-content/365-ig-reels.md`).
Dispatch keys remain flat and globally unique; hierarchy is location plus
metadata, not part of the key syntax.

Contract returned by scan_entries():
  key, title, marker, line, path, backlog, theme, epic, platform, format,
  kind, editorial_review, defaults, metadata

`backlog` is the path relative to the backlogs root without `.md`, using
forward slashes (`ux/365-daily-content/365-ig-reels`). Legacy flat files
therefore keep their historical stem (`code`, `ux`). `README.md` and
`THEME.md` are organizational documents and are never story backlogs.

Vendored per skill's scripts/ dir like cardlayout.py: when you change
this file, copy it to every scripts/ dir that carries it.
"""
from __future__ import annotations

import re
from pathlib import Path

import yaml

ENTRY_RE = re.compile(
    r"^- \[(?P<mark>[ xA?\-])\] (?P<key>\S+?)"
    r"(?:\s+—\s+(?P<title>.*)|\s+(?P<tail>.*))?$"
)
FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)
META_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$")
ORG_DOCS = {"README.md", "THEME.md"}


def frontmatter(text: str) -> dict:
    m = FM_RE.match(text or "")
    if not m:
        return {}
    try:
        data = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError:
        return {}
    return data if isinstance(data, dict) else {}


def backlog_id(path: Path, backlogs_root: Path) -> str:
    try:
        rel = path.relative_to(backlogs_root)
    except ValueError:
        rel = path.name
    if isinstance(rel, Path):
        return rel.with_suffix("").as_posix()
    return str(rel).removesuffix(".md")


def iter_backlog_files(backlogs_root: Path):
    """Every story-bearing backlog markdown file, deterministic order."""
    if not backlogs_root.is_dir():
        return []
    return sorted(
        p for p in backlogs_root.rglob("*.md")
        if p.is_file() and p.name not in ORG_DOCS
    )


def inline_metadata(title_tail: str) -> dict:
    """Pipe metadata from a story line (`| key: value | key2: value`)."""
    out = {}
    for part in title_tail.split("|")[1:]:
        m = META_RE.match(part.strip())
        if m:
            out[m.group(1).replace("-", "_")] = m.group(2).strip()
    return out


def infer_hierarchy(path: Path, backlogs_root: Path) -> dict:
    """Infer dept/theme/epic from folder position. In the target layout
    `ux/{theme}/{epic-file}.md`, path parts under backlogs are
    [dept, theme, file]. Flat legacy files infer only dept=stem."""
    try:
        rel = path.relative_to(backlogs_root)
    except ValueError:
        return {}
    parts = rel.parts
    out = {}
    if len(parts) >= 3:
        out["dept"] = parts[0]
        out["theme"] = parts[1]
    elif len(parts) == 2:
        out["dept"] = parts[0]
    elif len(parts) == 1:
        out["dept"] = path.stem
    return out


def strip_html_comments(text: str) -> str:
    """Blank HTML comments while preserving line numbers. Backlog templates
    use commented example items; examples are documentation, never worklist
    entries."""
    def blank(m):
        return "".join("\n" if c == "\n" else " " for c in m.group(0))
    return re.sub(r"<!--.*?-->", blank, text or "", flags=re.S)


def scan_file(path: Path, backlogs_root: Path) -> list:
    text = path.read_text(encoding="utf-8", errors="replace")
    fm = frontmatter(text)
    inferred = infer_hierarchy(path, backlogs_root)
    bid = backlog_id(path, backlogs_root)
    entries = []
    scan_text = strip_html_comments(text)
    for lineno, line in enumerate(scan_text.splitlines(), start=1):
        m = ENTRY_RE.match(line.strip())
        if not m:
            continue
        title = (m.group("title") or m.group("tail") or "").strip()
        md = inline_metadata(title)
        defaults = fm.get("defaults") if isinstance(fm.get("defaults"), dict) else {}
        display_title = "" if title.startswith("|") else title.split("|", 1)[0].strip()
        entries.append({
            "key": m.group("key"),
            "title": display_title,
            "marker": m.group("mark"),
            "line": lineno,
            "path": str(path),
            "backlog": bid,
            "backlog_stem": path.stem,
            "theme": md.get("theme") or fm.get("theme") or inferred.get("theme"),
            "epic": md.get("epic") or fm.get("epic") or path.stem,
            "platform": md.get("platform") or fm.get("platform"),
            "format": md.get("format") or fm.get("format") or fm.get("surface"),
            "kind": md.get("kind"),
            "editorial_review": md.get("editorial_review") or defaults.get("editorial_review"),
            "defaults": defaults,
            "metadata": {**defaults, **md},
        })
    return entries


def scan_entries(backlogs_root: Path) -> list:
    out = []
    for path in iter_backlog_files(backlogs_root):
        out.extend(scan_file(path, backlogs_root))
    return out


def entries_by_key(backlogs_root: Path) -> dict:
    """key -> entry; duplicate keys collapse deterministically to the first
    sorted path. Callers that need hard validation should use duplicates()."""
    out = {}
    for e in scan_entries(backlogs_root):
        out.setdefault(e["key"], e)
    return out


def duplicates(backlogs_root: Path) -> dict:
    seen = {}
    for e in scan_entries(backlogs_root):
        seen.setdefault(e["key"], []).append(e)
    return {k: v for k, v in seen.items() if len(v) > 1}


def expand_backlog_map(data: dict, orch: Path) -> dict:
    """Expand a cdo.backlog_map object into {backlog-id-or-stem: Path}.

    Directory values are live recursive backlog roots: every story-bearing
    markdown file beneath them enters the map under its path-derived backlog
    id, with the unique file stem retained as a compatibility alias. This is
    the single directory-expansion implementation used by preflight and card
    filing; malformed JSON/type validation stays with the CLI caller.
    """
    files = {}
    for stem, rel in (data or {}).items():
        p = Path(str(rel))
        p = p if p.is_absolute() else Path(orch) / p
        if p.is_dir():
            for child in iter_backlog_files(p):
                bid = normalize_declared_backlog(str(child))
                if "backlogs" in child.parts:
                    bid = "/".join(child.parts[child.parts.index("backlogs") + 1:])[:-3]
                files[bid] = child
                files.setdefault(child.stem, child)
        else:
            files[normalize_declared_backlog(str(stem))] = p
    return files


def normalize_declared_backlog(value: str) -> str:
    """Normalize config/card forms (`ux`, `backlogs/ux.md`, nested ids)."""
    v = str(value or "").replace("\\", "/").strip()
    if v.startswith("backlogs/"):
        v = v[len("backlogs/"):]
    if v.endswith(".md"):
        v = v[:-3]
    return v.strip("/")


def resolve_backlog_file(backlogs_root: Path, declared: str):
    """Resolve a configured/card backlog reference to a file.

    Exact nested ids win. Flat stems remain supported; a stem matching
    multiple foldered files is ambiguous and returns None rather than
    guessing."""
    want = normalize_declared_backlog(declared)
    files = iter_backlog_files(backlogs_root)
    for f in files:
        if backlog_id(f, backlogs_root) == want:
            return f
    matches = [f for f in files if f.stem == Path(want).name]
    return matches[0] if len(matches) == 1 else None


def declared_matches_entry(declared: str, entry_backlog: str) -> bool:
    """Whether a department manifest's `backlog:` value owns an entry."""
    want = normalize_declared_backlog(declared)
    have = normalize_declared_backlog(entry_backlog)
    if want == have or have.startswith(want + "/"):
        return True
    # Dept manifests historically name only the flat stem. Foldered epic
    # files are required to keep unique stems, so this remains unambiguous
    # in the supported layout.
    return Path(want).name == Path(have).name
