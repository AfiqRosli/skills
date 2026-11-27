#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""calendar.py — the editorial view, counted.

Parses content/calendar.md — one line per piece: `- {date} → {key} →
{title} → {status}` (drafted | published | queued) — and emits the state
the calendar capability reports: counts per status plus the next queued
key (calendar.md is kept newest-first, so the first queued line is next).

The prompt owns line-writing and status/kind judgment; this script owns
the counting.

Usage:
  uv run calendar.py --orchestration-dir /path/docs/orchestration [-o result.json]

Exit codes: 0=ok, 2=error
"""

import argparse
import json
import re
import sys
from pathlib import Path

# `- 2026-11-28 → CT3 → title → queued` (also tolerates `->`)
ENTRY_RE = re.compile(
    r"^\s*-?\s*(?P<date>[^→\-\s][^→]*?)\s*(?:→|->)\s*(?P<key>\S+)\s*(?:→|->)\s*"
    r"(?P<title>.*?)\s*(?:→|->)\s*(?P<status>queued|published|drafted)\s*$",
    re.IGNORECASE,
)
STATUSES = ("queued", "published", "drafted")


def parse_args():
    p = argparse.ArgumentParser(description="Count content/calendar.md state.")
    p.add_argument("--orchestration-dir", required=True)
    p.add_argument("-o", "--output")
    return p.parse_args()


def main():
    args = parse_args()
    cfile = Path(args.orchestration_dir) / "content" / "calendar.md"
    entries = []
    if cfile.is_file():
        for line in cfile.read_text(encoding="utf-8", errors="replace").splitlines():
            m = ENTRY_RE.match(line)
            if m:
                entries.append({k: (m.group(k) or "").strip()
                                for k in ("date", "key", "title", "status")})

    counts = {s: sum(1 for e in entries if e["status"].lower() == s)
              for s in STATUSES}
    nxt = next((e for e in entries if e["status"].lower() == "queued"), None)

    result = {"status": "ok",
              "counts": counts,
              "queued": counts["queued"],
              "published": counts["published"],
              "next": nxt["key"] if nxt else None,
              "entries": len(entries)}
    out = json.dumps(result, indent=2)
    if args.output:
        Path(args.output).write_text(out, encoding="utf-8")
    else:
        print(out)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
