#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6.0"]
# ///
"""dispatch-order.py — freeze an explicit Operator dispatch instruction.

Confirmation makes work pool-eligible; it never authorizes execution. This
script is the narrow gate between intent and execution: given an explicit
instruction and either `--keys` or `--all-confirmed`, it computes readiness
with ready-set.py, freezes the ready keys in emitted order, and writes an
auditable order under `dispatch-orders/YYYY-MM-DD-NNN.yaml`.

An order is a fixed key set. Later confirmations never join it. `ready-set.py`
remains advisory readiness computation and is never authorization by itself.

Usage:
  uv run dispatch-order.py --orchestration-dir /path/docs/orchestration
      --project-root /path/project --instruction "dispatch UX365-IGR-W01"
      (--keys UX365-IGR-W01[,K2] | --all-confirmed)
      [--actor Operator] [--allow-waiting] [-o result.json]

Exit codes: 0=order created, 1=refused (nothing ready / bad input), 2=error
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from backlogindex import scan_entries
from orderlifecycle import completion_errors


def parse_args():
    p = argparse.ArgumentParser(description="Create a frozen dispatch order.")
    p.add_argument("--orchestration-dir", required=True)
    p.add_argument("--project-root", required=True)
    p.add_argument("--instruction", default="",
                   help="verbatim Operator instruction being authorized")
    p.add_argument("--keys", default="", help="comma-separated explicit keys")
    p.add_argument("--all-confirmed", action="store_true",
                   help="freeze every key in pool.confirmed at creation time")
    p.add_argument("--filter", action="append", default=[],
                   metavar="NAME=VALUE",
                   help="narrow selection by backlog metadata (repeatable; "
                        "backlog=ux matches the ux/ folder tree)")
    p.add_argument("--actor", default="operator-directive")
    p.add_argument("--complete", default="",
                   help="mark an existing order artifact completed after "
                        "ledger-verified terminal coverage")
    p.add_argument("--waive", action="append", default=[], metavar="KEY",
                   help="explicitly waive one unfinished frozen key when "
                        "completing an order (repeatable; recorded on the artifact)")
    p.add_argument("--allow-waiting", action="store_true",
                   help="create the order when some requested keys wait; ready "
                        "keys still freeze in ready-set order")
    p.add_argument("-o", "--output")
    return p.parse_args()


def emit(result: dict, code: int, out: str):
    blob = json.dumps(result, indent=2)
    if out:
        Path(out).write_text(blob, encoding="utf-8")
    else:
        print(blob)
    sys.exit(code)


def ledger_confirmed(orch: Path) -> list:
    path = orch / "flow-ledger.yaml"
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return list((data.get("pool") or {}).get("confirmed") or [])


def next_order_path(order_dir: Path, day: str) -> tuple[str, Path]:
    order_dir.mkdir(parents=True, exist_ok=True)
    used = []
    for f in order_dir.glob(f"{day}-*.yaml"):
        try:
            used.append(int(f.stem.rsplit("-", 1)[1]))
        except (ValueError, IndexError):
            pass
    n = max(used, default=0) + 1
    oid = f"do-{day.replace('-', '')}-{n:03d}"
    return oid, order_dir / f"{day}-{n:03d}.yaml"


def parse_filters(raw_filters: list):
    filters = {}
    for raw in raw_filters or []:
        if "=" not in raw:
            raise ValueError(f"--filter needs NAME=VALUE, got {raw!r}")
        name, value = raw.split("=", 1)
        name, value = name.strip().replace("-", "_"), value.strip()
        if not name or not value:
            raise ValueError(f"--filter needs NAME=VALUE, got {raw!r}")
        filters[name] = value
    return filters


def entry_matches(entry: dict, filters: dict) -> bool:
    for name, want in filters.items():
        if name == "backlog":
            have = str(entry.get("backlog") or "")
            prefix = want.rstrip("/") + "/"
            if have != want.rstrip("/") and not have.startswith(prefix):
                return False
            continue
        have = entry.get(name)
        if have is None:
            have = (entry.get("metadata") or {}).get(name)
        if str(have or "") != want:
            return False
    return True


def filter_keys(keys: list, entries: dict, filters: dict) -> list:
    if not filters:
        return list(keys)
    return [k for k in keys if k in entries and entry_matches(entries[k], filters)]


def main():
    args = parse_args()
    orch = Path(args.orchestration_dir).resolve()
    root = Path(args.project_root).resolve()
    if not orch.is_dir():
        emit({"errors": [f"orchestration dir not found: {orch}"]}, 2, args.output)
    if args.complete:
        order_path = Path(args.complete)
        if not order_path.is_absolute():
            order_path = orch / "dispatch-orders" / args.complete
        if not order_path.is_file():
            emit({"errors": [f"dispatch order not found: {order_path}"]}, 1, args.output)
        doc = yaml.safe_load(order_path.read_text(encoding="utf-8")) or {}
        keys = list(doc.get("keys") or [])
        waived = []
        for raw in args.waive:
            waived.extend(k.strip() for k in raw.split(",") if k.strip())
        errors, cov = completion_errors(orch, keys, waived)
        if errors:
            emit({"status": "refused", "errors": errors,
                  "terminal_coverage": cov}, 1, args.output)
        doc["status"] = "completed"
        doc["completed_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        doc["terminal_coverage"] = cov["statuses"]
        if waived:
            doc["waived_keys"] = waived
        order_path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True),
                              encoding="utf-8")
        emit({"status": "completed", "order": {"id": doc.get("id"),
              "path": str(order_path), "keys": keys,
              "waived_keys": waived}}, 0, args.output)

    if not args.instruction.strip():
        emit({"errors": ["--instruction is required when creating an order"]},
             1, args.output)
    if bool(args.keys.strip()) == bool(args.all_confirmed):
        emit({"errors": ["choose exactly one selection: --keys or --all-confirmed"]},
             1, args.output)

    try:
        filters = parse_filters(args.filter)
    except ValueError as e:
        emit({"errors": [str(e)]}, 1, args.output)
    entries = {e["key"]: e for e in scan_entries(orch / "backlogs")}

    if args.all_confirmed:
        requested = filter_keys(ledger_confirmed(orch), entries, filters)
        selection = "all-confirmed"
    else:
        requested = [k.strip() for k in args.keys.split(",") if k.strip()]
        unmatched = [k for k in requested
                     if k not in entries or not entry_matches(entries[k], filters)]
        if unmatched:
            emit({"errors": ["explicit keys do not match the dispatch filters: "
                             + ", ".join(unmatched)]}, 1, args.output)
        selection = "explicit-keys"
    if not requested:
        emit({"errors": ["no keys selected for dispatch"
                         + (" after filters" if filters else "")]}, 1, args.output)

    ready_script = Path(__file__).parent / "ready-set.py"
    proc = subprocess.run(
        [sys.executable, str(ready_script), "--orchestration-dir", str(orch),
         "--project-root", str(root), "--keys", ",".join(requested)],
        capture_output=True, text=True)
    try:
        ready = json.loads(proc.stdout)
    except json.JSONDecodeError:
        emit({"errors": [f"ready-set produced no usable result: {proc.stderr.strip() or proc.stdout[:300]}"]},
             2, args.output)
    if proc.returncode not in (0,) or ready.get("errors"):
        emit({"errors": ["ready-set refused readiness computation"] +
                         list(ready.get("errors") or [])}, 2, args.output)

    ready_keys = list(ready.get("dispatch_now") or [])
    waiting = ready.get("waiting") or {}
    if not ready_keys:
        emit({"status": "refused", "errors": ["nothing selected is ready"],
              "waiting": waiting}, 1, args.output)
    if waiting and not args.allow_waiting:
        emit({"status": "refused",
              "errors": ["some selected keys are not ready; reissue with only "
                         "ready keys or pass --allow-waiting for a partial order"],
              "ready": ready_keys, "waiting": waiting}, 1, args.output)

    now = datetime.now(timezone.utc)
    day = now.strftime("%Y-%m-%d")
    oid, path = next_order_path(orch / "dispatch-orders", day)
    doc = {
        "schema_version": 1,
        "id": oid,
        "created_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "created_by": args.actor,
        "instruction": args.instruction,
        "status": "pending",
        "fixed": True,
        "selection": {
            "kind": selection,
            "requested_keys": requested,
            "filters": filters,
        },
        "keys": ready_keys,
        "readiness": {
            "computed_at": ready.get("computed_at"),
            "waiting": waiting,
        },
    }
    text = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)
    emit({"status": "created", "order": {"id": oid, "path": str(path),
          "keys": ready_keys, "waiting": waiting}}, 0, args.output)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(json.dumps({"errors": [f"runtime error: {e}"]}))
        sys.exit(2)
