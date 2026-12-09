#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Validate PULL metadata in the growth content backlog.

Checks CT items in backlogs/content.md. Unaligned items may remain
`pull: unassessed`; alignment-filed `[A]` and confirmed `[x]` items must
carry a terminal pull-framework verdict. The verdict itself is prompt-side
judgment — this script only validates the structured metadata invariant.

Usage:
  uv run scripts/validate-pull.py --orchestration-dir PATH [-o result.json]

Exit codes: 0=pass, 1=validation findings, 2=runtime error
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

VALID_STATUSES = {
    "active-pull",
    "latent-pull",
    "partial-pull",
    "no-pull-visible",
    "insufficient-evidence",
}
ENTRY_RE = re.compile(
    r"^- \[(?P<mark>[ xA?\-])\] (?P<key>CT\S+?)"
    r"(?:\s+—\s+(?P<title>.*)|\s+(?P<tail>.*))?$"
)
META_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:\s*(.*)$")


def parse_args():
    p = argparse.ArgumentParser(
        description="Validate pull metadata in the growth content backlog."
    )
    p.add_argument("--orchestration-dir", required=True)
    p.add_argument("--backlog", default="backlogs/content.md",
                   help="orchestration-relative backlog path")
    p.add_argument("--key", help="validate one CT key only")
    p.add_argument("-o", "--output")
    return p.parse_args()


def metadata(title_tail: str) -> dict:
    out = {}
    for part in title_tail.split("|")[1:]:
        m = META_RE.match(part.strip())
        if m:
            out[m.group(1).replace("-", "_")] = m.group(2).strip()
    return out


def scan_backlog(path: Path, wanted_key: str | None = None) -> tuple[list, int]:
    findings = []
    checked = 0
    if not path.is_file():
        return findings, checked
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        m = ENTRY_RE.match(line.strip())
        if not m:
            continue
        key = m.group("key")
        if wanted_key and key != wanted_key:
            continue
        checked += 1
        mark = m.group("mark")
        tail = (m.group("title") or m.group("tail") or "").strip()
        pull = metadata(tail).get("pull")
        issue = None
        if pull is not None and pull not in VALID_STATUSES | {"unassessed"}:
            issue = "unknown-pull-status"
        elif mark in {"A", "x"}:
            if pull is None:
                issue = "missing-pull-status"
            elif pull == "unassessed":
                issue = "unassessed-after-alignment"
        if issue:
            findings.append({
                "line": lineno,
                "key": key,
                "marker": mark,
                "issue": issue,
                "pull": pull,
            })
    return findings, checked


def emit(result: dict, code: int, output: str | None):
    blob = json.dumps(result, indent=2)
    if output:
        Path(output).write_text(blob, encoding="utf-8")
    else:
        print(blob)
    sys.exit(code)


def main():
    args = parse_args()
    orch = Path(args.orchestration_dir).resolve()
    path = orch / args.backlog
    findings, checked = scan_backlog(path, args.key)
    status = "pass" if not findings else "fail"
    emit({
        "status": status,
        "backlog": str(path),
        "checked": checked,
        "key": args.key,
        "findings": findings,
        "valid_statuses": sorted(VALID_STATUSES),
    }, 0 if not findings else 1, args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
