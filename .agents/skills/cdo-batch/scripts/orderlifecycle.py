#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Shared frozen-dispatch-order lifecycle checks.

Not a CLI. Terminal coverage is ledger-derived here — never prompt-trusted —
so dispatch-order completion and drain continuation validate the same fact.
"""
from pathlib import Path

import yaml

TERMINAL_STATUSES = {"done", "verified", "shipped", "blocked", "killed", "deferred"}


def story_states(orch: Path) -> dict:
    path = Path(orch) / "flow-ledger.yaml"
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except (OSError, yaml.YAMLError):
        return {}
    return data.get("stories") or {}


def coverage(orch: Path, keys: list) -> dict:
    """key -> ledger status for every frozen key, plus unfinished remainder."""
    states = story_states(orch)
    statuses = {}
    for key in keys:
        row = states.get(key)
        statuses[key] = row.get("status") if isinstance(row, dict) else None
    unfinished = [k for k in keys if statuses.get(k) not in TERMINAL_STATUSES]
    return {"statuses": statuses, "unfinished": unfinished,
            "terminal": [k for k in keys if k not in unfinished]}


def completion_errors(orch: Path, keys: list, waived: list) -> tuple[list, dict]:
    """Validate terminal coverage. Waivers must name unfinished frozen keys."""
    cov = coverage(orch, keys)
    frozen = set(keys)
    unfinished = set(cov["unfinished"])
    errors = []
    unknown = [k for k in waived if k not in frozen]
    unnecessary = [k for k in waived if k in frozen and k not in unfinished]
    if unknown:
        errors.append("waived keys are outside the frozen order: " + ", ".join(unknown))
    if unnecessary:
        errors.append("waived keys already reached terminal ledger state: " + ", ".join(unnecessary))
    missing = [k for k in cov["unfinished"] if k not in set(waived)]
    if missing:
        errors.append("frozen keys have not reached a terminal ledger state; "
                      "finish them or pass --waive KEY explicitly: " + ", ".join(missing))
    return errors, cov
