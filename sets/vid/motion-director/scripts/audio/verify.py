#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy>=1.24", "scipy>=1.10"]
# ///
"""Prove every sound effect lands on its cue in a finished video.

Usage (from the project root):
  uv run <skill>/scripts/audio/verify.py out/vertical.final.mp4
  uv run <skill>/scripts/audio/verify.py out/clips/hook.final.mp4 --solo hook

For each cue in docs/cues.json, finds where that effect actually sits in the video's
soundtrack (cross-correlation with the effect file, so music underneath doesn't fool
it) and reports the error. Fails if any effect is more than 10 ms off.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from common import SR, clock, cue_time, load, read_project  # noqa: E402

TOLERANCE_MS = 10


def machine_result(video, ok, rows, worst):
    return {"status": "ok" if ok else "failed", "command": "audio/verify",
            "video": video, "artifacts": [],
            "errors": [] if ok else ["one or more effects are outside tolerance"],
            "tolerance_ms": TOLERANCE_MS, "checks": rows,
            "worst_error_ms": None if worst == 1e9 else worst,
            "fix": "move cue or effect hit onto its measured beat" if not ok else ""}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video", help="final video whose sound sync is verified")
    ap.add_argument("--solo", default=None, help="scene id when verifying a solo clip")
    ap.add_argument("--json", action="store_true", help="emit one machine-readable result object")
    args = ap.parse_args()
    y = load(args.video)
    cfg = read_project()
    solo = args.solo
    shift, dur = clock(cfg, solo)
    cues = json.loads(Path("docs/cues.json").read_text())
    kit = json.loads(Path("docs/kit.json").read_text())

    worst = 0.0
    rows = []
    for c in cues:
        t = cue_time(c, cfg) - shift
        if not (0 <= t < dur):
            continue  # belongs to another scene
        k = kit[c["sound"]]
        tpl = load(k["file"])
        expected_start = t - k["hit"]
        pad = 0.15
        a = max(0, int((expected_start - pad) * SR))
        seg = y[a:a + len(tpl) + int(2 * pad * SR)]
        if len(seg) < len(tpl):
            rows.append({"sound": c["sound"], "cue": t, "error_ms": None, "ok": False, "reason": "outside-video"})
            if not args.json:
                print(f"{c['sound']:12s} at {t:7.3f}s  ✗ outside the video")
            worst = max(worst, 1e9)
            continue
        corr = np.correlate(seg, tpl, mode="valid")
        found_start = (a + int(np.argmax(np.abs(corr)))) / SR
        err = (found_start - expected_start) * 1000
        worst = max(worst, abs(err))
        mark = "✓" if abs(err) <= TOLERANCE_MS else "✗"
        rows.append({"sound": c["sound"], "cue": t, "landed": found_start + k["hit"], "error_ms": err, "ok": abs(err) <= TOLERANCE_MS})
        if not args.json:
            print(f"{c['sound']:12s} cue {t:7.3f}s  landed {found_start + k['hit']:7.3f}s  error {err:+6.1f} ms  {mark}")

    ok = worst <= TOLERANCE_MS
    result = machine_result(args.video, ok, rows, worst)
    if args.json:
        print(json.dumps(result))
    elif ok:
        print(f"All effects within {TOLERANCE_MS} ms of their cues.")
    if not ok:
        if not args.json:
            print(f"Some effects are off by more than {TOLERANCE_MS} ms.", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
